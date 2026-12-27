"""Decoders for epochs [n, ch, t] -> class probabilities (sklearn-style fit / predict_proba).

    from sdx.decoders import make_decoder
    est = make_decoder("riemann_ts_lr", sfreq=125)
    est.fit(X_train, y_train)
    P = est.predict_proba(X_test)            # columns follow est.classes_ (labels seen in training)

name             | features                                                  | classifier
---------------- | --------------------------------------------------------- | -------------------
prior            | none: Laplace-smoothed training prior                     | -
bandpower_lr     | log10 band power (theta, alpha, beta, low-gamma) per ch   | LR
riemann_ts_lr    | OAS covariance -> Riemannian tangent space                | LR
fb_riemann_ts_lr | per band (4-8, 8-13, 13-20, 20-30, 30-45 Hz) cov -> TS    | LR
csp_lda          | band-pass 8-30 Hz -> OAS cov -> multiclass CSP log-var    | shrinkage LDA + T
erp_slda         | low-pass 8 Hz -> decimate to ~20 Hz -> flatten            | shrinkage LDA + T
xdawn_ts_lr      | Xdawn covariances (OAS) -> tangent space                  | LR
shallow_net      | braindecode ShallowFBCSPNet (torch, CPU)                  | early stop + T
eegnet           | braindecode EEGNet                                        | early stop + T
flat_lr          | X.reshape(n, -1): precomputed features (timing, EOG, ...) | LR

LR = standardize -> L2 logistic regression whose strength alpha (= 1/C) is chosen by inner
contiguous CV (log-loss) on the training data only; T = temperature scaling fitted on inner
out-of-fold predictions (calibrate=True). Inner folds/validation blocks are contiguous in the row
order given, so pass training trials in chronological order (sdx.data.select does).
Filters inside decoders act on the window you pass; filtering the full epoch in load_epochs is
better when you can. make_decoder(..., select_k=k) wraps any decoder with nested channel selection.
"""

from __future__ import annotations

import copy
import inspect
import warnings
from typing import Sequence

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.exceptions import ConvergenceWarning
from sklearn.preprocessing import StandardScaler

from .confounds import logpower_features, usable_bands
from .data import filter_epochs
from .metrics import clip_probs, expand_proba, fit_temperature, prior_from_labels, softmax

DEFAULT_ALPHAS: tuple[float, ...] = (0.1, 1.0, 10.0, 100.0, 1000.0, 10000.0)
FILTER_BANK: tuple[tuple[float, float], ...] = ((4, 8), (8, 13), (13, 20), (20, 30), (30, 45))


# ----------------------------------------------------------------------------- helpers
def contiguous_folds(n: int, n_folds: int) -> list[tuple[np.ndarray, np.ndarray]]:
    """Inner CV folds: contiguous validation blocks in row order."""
    n_folds = int(max(2, min(n_folds, n)))
    idx = np.arange(n)
    return [(np.setdiff1d(idx, b), b) for b in np.array_split(idx, n_folds)]


def _check_X(X: object, ndim: tuple[int, ...]) -> np.ndarray:
    X = np.asarray(X)
    if X.ndim not in ndim:
        raise ValueError(f"expected X with ndim in {ndim}, got shape {X.shape}")
    if not np.isfinite(X).all():
        raise ValueError("X contains non-finite values")
    return X


def _lr(alpha: float, max_iter: int):
    from sklearn.linear_model import LogisticRegression

    if "alpha" in inspect.signature(LogisticRegression).parameters:  # sklearn >= 1.10
        return LogisticRegression(alpha=float(alpha), max_iter=max_iter)
    return LogisticRegression(C=1.0 / float(alpha), max_iter=max_iter)


def _temper(P: np.ndarray, T: float) -> np.ndarray:
    if T == 1.0:
        return P
    return softmax(np.log(clip_probs(P)) / T, axis=1)


def _oof_proba(make, X: np.ndarray, y: np.ndarray, k: int, n_inner: int) -> np.ndarray:
    """Out-of-fold probabilities over k classes from contiguous inner folds."""
    P = np.zeros((len(y), k))
    for tr, va in contiguous_folds(len(y), n_inner):
        prior = prior_from_labels(y[tr], k)
        present = np.unique(y[tr])
        if len(present) < 2:
            P[va] = prior
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            m = make().fit(X[tr], y[tr])
        P[va] = expand_proba(m.predict_proba(X[va]), m.classes_, k, prior)
    return P


# ----------------------------------------------------------------------------- base
class EpochDecoder(ClassifierMixin, BaseEstimator):
    """Base class: subclasses implement _fit(X, codes) and _proba(X) -> (n, k) over classes_."""

    _ndim: tuple[int, ...] = (3,)

    def fit(self, X, y):
        X = _check_X(X, self._ndim)
        y = np.asarray(y).astype(int)
        if len(X) != len(y):
            raise ValueError(f"{len(X)} epochs vs {len(y)} labels")
        self.classes_ = np.unique(y)
        codes = np.searchsorted(self.classes_, y)
        self.prior_ = prior_from_labels(codes, len(self.classes_))
        self.single_class_ = len(self.classes_) < 2
        if not self.single_class_:
            self._fit(X, codes)
        return self

    def predict_proba(self, X) -> np.ndarray:
        X = _check_X(X, self._ndim)
        if self.single_class_:
            return np.ones((len(X), 1))
        P = np.asarray(self._proba(X), dtype=float)
        return P / P.sum(axis=1, keepdims=True)

    def predict(self, X) -> np.ndarray:
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]

    def _fit(self, X: np.ndarray, y: np.ndarray) -> None:  # pragma: no cover - abstract
        raise NotImplementedError

    def _proba(self, X: np.ndarray) -> np.ndarray:  # pragma: no cover - abstract
        raise NotImplementedError


class PriorDecoder(EpochDecoder):
    """Predicts the (Laplace-smoothed) training class prior for every trial."""

    _ndim = (2, 3)

    def __init__(self, alpha: float = 1.0, sfreq: float | None = None):
        self.alpha = alpha
        self.sfreq = sfreq

    def _fit(self, X, y):
        self.prior_ = prior_from_labels(y, len(self.classes_), self.alpha)

    def _proba(self, X):
        return np.tile(self.prior_, (len(X), 1))


# ----------------------------------------------------------------------------- feature extractors
# Two stages: pre(X) is per-trial and label-free (computed once for all rows, no leakage possible);
# make_post() returns the stage fitted on training rows only (fit(Z, y) / transform(Z)), or None.
class _Fx:
    def pre(self, X):  # pragma: no cover - abstract
        raise NotImplementedError

    def make_post(self):
        return None


class _LogPowerFx(_Fx):
    def __init__(self, sfreq: float, bands):
        self.sfreq, self.bands = sfreq, bands

    def pre(self, X):
        return logpower_features(X, self.sfreq, self.bands)


class _FlatFx(_Fx):
    def pre(self, X):
        return np.asarray(X, dtype=np.float64).reshape(len(X), -1)


def _covs(X, sfreq, band, estimator: str) -> np.ndarray:
    from pyriemann.utils.covariance import covariances

    Xf = filter_epochs(X, sfreq, band) if band else np.asarray(X, dtype=np.float64)
    return covariances(Xf, estimator=estimator)


class _TS:
    def __init__(self, metric: str):
        self.metric = metric

    def fit(self, C, y=None):
        from pyriemann.tangentspace import TangentSpace

        self.ts_ = TangentSpace(metric=self.metric).fit(C)
        return self

    def transform(self, C):
        return self.ts_.transform(C)


class _BandTS:
    def __init__(self, metric: str):
        self.metric = metric

    def fit(self, C, y=None):  # C: (n, bands, ch, ch)
        self.parts_ = [_TS(self.metric).fit(C[:, b]) for b in range(C.shape[1])]
        return self

    def transform(self, C):
        return np.hstack([p.transform(C[:, b]) for b, p in enumerate(self.parts_)])


class _CovTSFx(_Fx):
    def __init__(self, sfreq, band, estimator: str, metric: str):
        self.sfreq, self.band, self.estimator, self.metric = sfreq, band, estimator, metric

    def pre(self, X):
        return _covs(X, self.sfreq, self.band, self.estimator)

    def make_post(self):
        return _TS(self.metric)


class _FBCovTSFx(_Fx):
    def __init__(self, sfreq, bands, estimator: str, metric: str):
        self.sfreq, self.bands, self.estimator, self.metric = sfreq, bands, estimator, metric

    def pre(self, X):
        bl = usable_bands(list(self.bands), self.sfreq)
        return np.stack([_covs(X, self.sfreq, (lo, hi), self.estimator) for _, lo, hi in bl], axis=1)

    def make_post(self):
        return _BandTS(self.metric)


class _XdawnTS:
    def __init__(self, nfilter: int, estimator: str, metric: str):
        self.nfilter, self.estimator, self.metric = nfilter, estimator, metric

    def fit(self, X, y):
        from pyriemann.estimation import XdawnCovariances

        nf = int(max(1, min(self.nfilter, X.shape[1])))
        self.xd_ = XdawnCovariances(nfilter=nf, estimator=self.estimator, xdawn_estimator=self.estimator)
        self.ts_ = _TS(self.metric).fit(self.xd_.fit_transform(X, y))
        return self

    def transform(self, X):
        return self.ts_.transform(self.xd_.transform(X))


class _XdawnTSFx(_Fx):
    def __init__(self, sfreq, band, nfilter: int, estimator: str, metric: str):
        self.sfreq, self.band, self.nfilter, self.estimator, self.metric = sfreq, band, nfilter, estimator, metric

    def pre(self, X):
        return filter_epochs(X, self.sfreq, self.band) if self.band else np.asarray(X, dtype=np.float64)

    def make_post(self):
        return _XdawnTS(self.nfilter, self.estimator, self.metric)


# ----------------------------------------------------------------------------- LR decoders
class _FeatureLR(EpochDecoder):
    """features -> standardize -> L2 LR (alpha by inner contiguous CV) -> temperature."""

    def _extractor(self) -> _Fx:  # pragma: no cover - abstract
        raise NotImplementedError

    def _fit(self, X, y):
        k = len(self.classes_)
        alphas = sorted(float(a) for a in np.atleast_1d(self.alphas))
        need_inner = len(alphas) > 1 or bool(self.calibrate)
        self.fx_ = self._extractor()
        Z = self.fx_.pre(X)
        oof = [np.zeros((len(y), k)) for _ in alphas]
        self.inner_logloss_ = None
        best = 0
        if need_inner:
            for tr, va in contiguous_folds(len(y), self.n_inner):
                prior = prior_from_labels(y[tr], k)
                if len(np.unique(y[tr])) < 2:
                    for o in oof:
                        o[va] = prior
                    continue
                post = self.fx_.make_post()
                if post is None:
                    Ftr, Fva = Z[tr], Z[va]
                else:
                    post.fit(Z[tr], y[tr])
                    Ftr, Fva = post.transform(Z[tr]), post.transform(Z[va])
                sc = StandardScaler().fit(Ftr)
                Ftr, Fva = sc.transform(Ftr), sc.transform(Fva)
                for ai, a in enumerate(alphas):
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore", ConvergenceWarning)
                        lr = _lr(a, self.max_iter).fit(Ftr, y[tr])
                    oof[ai][va] = expand_proba(lr.predict_proba(Fva), lr.classes_, k, prior)
            r = np.arange(len(y))
            losses = np.array([np.mean(-np.log(clip_probs(o)[r, y])) for o in oof])
            best = int(np.flatnonzero(losses <= losses.min() + 1e-9).max())  # ties -> stronger penalty
            self.inner_logloss_ = losses.tolist()
        self.alpha_ = alphas[best]
        self.post_ = self.fx_.make_post()
        F = Z if self.post_ is None else self.post_.fit(Z, y).transform(Z)
        self.scaler_ = StandardScaler().fit(F)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            self.lr_ = _lr(self.alpha_, self.max_iter).fit(self.scaler_.transform(F), y)
        self.T_ = fit_temperature(np.log(clip_probs(oof[best])), y) if (self.calibrate and need_inner) else 1.0

    def _proba(self, X):
        Z = self.fx_.pre(X)
        F = Z if self.post_ is None else self.post_.transform(Z)
        P = expand_proba(self.lr_.predict_proba(self.scaler_.transform(F)), self.lr_.classes_, len(self.classes_), self.prior_)
        return _temper(P, self.T_)


class BandPowerLR(_FeatureLR):
    def __init__(self, sfreq=None, bands=None, alphas=DEFAULT_ALPHAS, n_inner=3, calibrate=True, max_iter=1000):
        self.sfreq, self.bands, self.alphas, self.n_inner, self.calibrate, self.max_iter = sfreq, bands, alphas, n_inner, calibrate, max_iter

    def _extractor(self):
        return _LogPowerFx(self.sfreq, self.bands)


class RiemannTSLR(_FeatureLR):
    def __init__(self, sfreq=None, band=None, estimator="oas", metric="riemann", alphas=DEFAULT_ALPHAS, n_inner=3, calibrate=True, max_iter=1000):
        self.sfreq, self.band, self.estimator, self.metric = sfreq, band, estimator, metric
        self.alphas, self.n_inner, self.calibrate, self.max_iter = alphas, n_inner, calibrate, max_iter

    def _extractor(self):
        return _CovTSFx(self.sfreq, self.band, self.estimator, self.metric)


class FBRiemannTSLR(_FeatureLR):
    def __init__(self, sfreq=None, bands=FILTER_BANK, estimator="oas", metric="riemann", alphas=DEFAULT_ALPHAS, n_inner=3, calibrate=True, max_iter=1000):
        self.sfreq, self.bands, self.estimator, self.metric = sfreq, bands, estimator, metric
        self.alphas, self.n_inner, self.calibrate, self.max_iter = alphas, n_inner, calibrate, max_iter

    def _extractor(self):
        return _FBCovTSFx(self.sfreq, self.bands, self.estimator, self.metric)


class XdawnTSLR(_FeatureLR):
    def __init__(self, sfreq=None, band=None, nfilter=2, estimator="oas", metric="riemann", alphas=DEFAULT_ALPHAS, n_inner=3, calibrate=True, max_iter=1000):
        self.sfreq, self.band, self.nfilter, self.estimator, self.metric = sfreq, band, nfilter, estimator, metric
        self.alphas, self.n_inner, self.calibrate, self.max_iter = alphas, n_inner, calibrate, max_iter

    def _extractor(self):
        return _XdawnTSFx(self.sfreq, self.band, self.nfilter, self.estimator, self.metric)


class FlatLR(_FeatureLR):
    """LR on X.reshape(n, -1); accepts [n, f] feature matrices (timing, confound features)."""

    _ndim = (2, 3)

    def __init__(self, sfreq=None, alphas=DEFAULT_ALPHAS, n_inner=3, calibrate=True, max_iter=1000):
        self.sfreq, self.alphas, self.n_inner, self.calibrate, self.max_iter = sfreq, alphas, n_inner, calibrate, max_iter

    def _extractor(self):
        return _FlatFx()


# ----------------------------------------------------------------------------- LDA decoders
class _CalibratedPipe(EpochDecoder):
    """fixed (label-free) transform -> sklearn pipeline; temperature from inner OOF predictions."""

    def _transform(self, X):  # pragma: no cover - abstract
        raise NotImplementedError

    def _pipe(self, n_channels: int):  # pragma: no cover - abstract
        raise NotImplementedError

    def _fit(self, X, y):
        Z = self._transform(X)
        k = len(self.classes_)
        self.T_ = 1.0
        if self.calibrate:
            oof = _oof_proba(lambda: self._pipe(X.shape[1]), Z, y, k, self.n_inner)
            self.T_ = fit_temperature(np.log(clip_probs(oof)), y)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            self.pipe_ = self._pipe(X.shape[1]).fit(Z, y)

    def _proba(self, X):
        P = expand_proba(self.pipe_.predict_proba(self._transform(X)), self.pipe_.classes_, len(self.classes_), self.prior_)
        return _temper(P, self.T_)


class CSPLDA(_CalibratedPipe):
    def __init__(self, sfreq=None, band=(8.0, 30.0), nfilter=6, estimator="oas", calibrate=True, n_inner=3):
        self.sfreq, self.band, self.nfilter, self.estimator, self.calibrate, self.n_inner = sfreq, band, nfilter, estimator, calibrate, n_inner

    def _transform(self, X):  # per-trial covariances (label-free)
        return _covs(X, self.sfreq, self.band, self.estimator)

    def _pipe(self, n_channels):
        from pyriemann.spatialfilters import CSP
        from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
        from sklearn.pipeline import make_pipeline

        return make_pipeline(
            CSP(nfilter=int(max(1, min(self.nfilter, n_channels))), log=True),
            LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto"),
        )


class ERPsLDA(_CalibratedPipe):
    def __init__(self, sfreq=None, lowpass=8.0, target_sfreq=20.0, calibrate=True, n_inner=3):
        self.sfreq, self.lowpass, self.target_sfreq, self.calibrate, self.n_inner = sfreq, lowpass, target_sfreq, calibrate, n_inner

    def _transform(self, X):
        sf = float(self.sfreq)
        Xf = filter_epochs(X, sf, (None, self.lowpass)) if self.lowpass and self.lowpass < sf / 2 else np.asarray(X, dtype=np.float64)
        step = max(1, int(round(sf / float(self.target_sfreq))))
        return Xf[..., ::step].reshape(len(X), -1)

    def _pipe(self, n_channels):
        from sklearn.discriminant_analysis import LinearDiscriminantAnalysis

        return LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")


# ----------------------------------------------------------------------------- neural nets
def _logits(out):
    while out.ndim > 2:
        out = out.mean(dim=-1)
    return out


class TorchNetDecoder(EpochDecoder):
    """braindecode ShallowFBCSPNet ('shallow') or EEGNet ('eegnet') with a plain CPU torch loop.

    Per-channel standardization from the training part; AdamW; early stopping on the last
    `val_fraction` of the training rows (a contiguous, most-recent block; never before min_epochs);
    best weights restored; temperature fitted on that validation block (slightly optimistic: the
    same block chose the epoch). Kernel/pool lengths scale with sfreq; EEGNet uses batch-norm
    momentum 0.1 instead of braindecode's Keras-style 0.01.
    """

    def __init__(
        self,
        sfreq=None,
        arch="shallow",
        max_epochs=150,
        patience=20,
        min_epochs=10,
        batch_size=32,
        lr=None,
        weight_decay=0.0,
        val_fraction=0.2,
        calibrate=True,
        seed=0,
        n_threads=None,
        model_kw=None,
    ):
        self.sfreq, self.arch, self.max_epochs, self.patience, self.batch_size = sfreq, arch, max_epochs, patience, batch_size
        self.min_epochs = min_epochs
        self.lr, self.weight_decay, self.val_fraction, self.calibrate = lr, weight_decay, val_fraction, calibrate
        self.seed, self.n_threads, self.model_kw = seed, n_threads, model_kw

    def _build(self, n_chans: int, n_times: int, n_outputs: int):
        import braindecode.models as bm

        kw = dict(self.model_kw or {})
        sf = float(self.sfreq)
        if self.arch == "shallow":
            ft = int(kw.pop("filter_time_length", max(3, round(25 * sf / 250))))
            pl = int(kw.pop("pool_time_length", max(3, round(75 * sf / 250))))
            ps = int(kw.pop("pool_time_stride", max(1, round(15 * sf / 250))))
            if n_times < ft + pl - 1:
                pl = n_times - ft + 1
                if pl < 2:
                    raise ValueError(f"window of {n_times} samples too short for shallow_net")
            return bm.ShallowFBCSPNet(
                n_chans=n_chans, n_outputs=n_outputs, n_times=n_times, filter_time_length=ft,
                pool_time_length=pl, pool_time_stride=ps, final_conv_length="auto", sfreq=sf, **kw,
            )
        if self.arch == "eegnet":
            if n_times < 32:
                raise ValueError("eegnet needs >= 32 samples")
            kl = int(kw.pop("kernel_length", max(4, min(round(64 * sf / 128), n_times // 2))))
            kw.setdefault("batch_norm_momentum", 0.1)  # braindecode default 0.01 (Keras-style) is too slow for small data
            return bm.EEGNet(n_chans=n_chans, n_outputs=n_outputs, n_times=n_times, kernel_length=kl, sfreq=sf, **kw)
        raise ValueError(f"unknown arch {self.arch!r}")

    def _fit(self, X, y):
        import torch

        if self.n_threads:
            torch.set_num_threads(int(self.n_threads))
        torch.use_deterministic_algorithms(True, warn_only=True)
        torch.manual_seed(self.seed)
        rng = np.random.default_rng(self.seed)
        X = np.asarray(X, dtype=np.float32)
        n, C, T = X.shape
        k = len(self.classes_)
        n_val = int(round(self.val_fraction * n)) if n >= 10 else 0
        n_val = min(n_val, n - 4) if n_val else 0
        tr = np.arange(n - n_val)
        va = np.arange(n - n_val, n)
        self.mean_ = X[tr].mean(axis=(0, 2))[:, None]
        self.std_ = X[tr].std(axis=(0, 2))[:, None] + 1e-6
        Z = torch.from_numpy(((X - self.mean_) / self.std_).astype(np.float32))
        yt = torch.from_numpy(np.asarray(y, dtype=np.int64))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model = self._build(C, T, k)
        lr = self.lr if self.lr is not None else (6.25e-4 if self.arch == "shallow" else 1e-3)
        opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=self.weight_decay)
        loss_fn = torch.nn.CrossEntropyLoss()
        best_loss, best_state, best_epoch, bad, epoch = np.inf, None, -1, 0, -1
        for epoch in range(int(self.max_epochs)):
            model.train()
            perm = rng.permutation(tr)
            for s in range(0, len(perm), int(self.batch_size)):
                b = torch.from_numpy(perm[s : s + int(self.batch_size)])
                if len(b) < 2:
                    continue
                opt.zero_grad()
                loss = loss_fn(_logits(model(Z[b])), yt[b])
                loss.backward()
                opt.step()
            if n_val:
                model.eval()
                with torch.no_grad():
                    v = float(loss_fn(_logits(model(Z[va])), yt[va]))
                if v < best_loss - 1e-4:
                    best_loss, best_state, best_epoch, bad = v, copy.deepcopy(model.state_dict()), epoch, 0
                else:
                    bad += 1
                    if bad >= self.patience and epoch + 1 >= self.min_epochs:
                        break
        if best_state is not None:
            model.load_state_dict(best_state)
        self.model_ = model.eval()
        self.best_epoch_, self.n_epochs_ = best_epoch, epoch + 1
        self.T_ = 1.0
        if self.calibrate and n_val:
            with torch.no_grad():
                self.T_ = fit_temperature(_logits(model(Z[va])).numpy().astype(np.float64), np.asarray(y)[va])

    def _proba(self, X):
        import torch

        Z = torch.from_numpy(((np.asarray(X, dtype=np.float32) - self.mean_) / self.std_).astype(np.float32))
        out = []
        with torch.no_grad():
            for s in range(0, len(Z), 256):
                out.append(_logits(self.model_(Z[s : s + 256])).numpy().astype(np.float64))
        return softmax(np.concatenate(out) / self.T_, axis=1)


# ----------------------------------------------------------------------------- channel selection
class ChannelSelected(EpochDecoder):
    """Nested channel selection: select_channels_nested on the training data, then fit `base`."""

    def __init__(self, base=None, k=8, method="fisher", sfreq=None):
        self.base, self.k, self.method, self.sfreq = base, k, method, sfreq

    def _fit(self, X, y):
        from .montage import select_channels_nested

        self.channels_ = select_channels_nested(X, y, self.k, self.method, sfreq=self.sfreq)
        self.base_ = clone(self.base).fit(X[:, self.channels_], y)

    def _proba(self, X):
        P = self.base_.predict_proba(X[:, self.channels_])
        return expand_proba(P, self.base_.classes_, len(self.classes_), self.prior_)


# ----------------------------------------------------------------------------- factory
_BUILDERS = {
    "prior": PriorDecoder,
    "bandpower_lr": BandPowerLR,
    "riemann_ts_lr": RiemannTSLR,
    "fb_riemann_ts_lr": FBRiemannTSLR,
    "csp_lda": CSPLDA,
    "erp_slda": ERPsLDA,
    "xdawn_ts_lr": XdawnTSLR,
    "shallow_net": lambda **kw: TorchNetDecoder(arch="shallow", **kw),
    "eegnet": lambda **kw: TorchNetDecoder(arch="eegnet", **kw),
    "flat_lr": FlatLR,
}
DECODER_NAMES: list[str] = list(_BUILDERS)
_NEEDS_SFREQ = set(DECODER_NAMES) - {"prior", "flat_lr", "riemann_ts_lr"}


def make_decoder(name: str, sfreq: float | None = None, select_k: int | None = None, select_method: str = "fisher", **kw) -> EpochDecoder:
    """Construct a fresh, unfitted decoder by name (see module docstring for the list).

    kw are passed to the decoder (e.g. alphas=(1.0,), calibrate=False, band=(8, 30), max_epochs=50).
    select_k wraps it in nested channel selection (method 'fisher' | 'univariate' | 'riemann').
    """
    if name not in _BUILDERS:
        raise ValueError(f"unknown decoder {name!r}; available: {DECODER_NAMES}")
    if sfreq is None and (name in _NEEDS_SFREQ or kw.get("band") or (select_k and select_method != "riemann")):
        raise ValueError(f"decoder {name!r} needs sfreq")
    est = _BUILDERS[name](sfreq=sfreq, **kw)
    if select_k:
        est = ChannelSelected(base=est, k=int(select_k), method=select_method, sfreq=sfreq)
    return est


def decoder_factory(name: str, sfreq: float | None = None, **kw):
    """Zero-argument factory for cross_validate / permutation_test."""
    return lambda: make_decoder(name, sfreq, **kw)


__all__: Sequence[str] = [
    "make_decoder", "decoder_factory", "DECODER_NAMES", "EpochDecoder", "PriorDecoder", "BandPowerLR",
    "RiemannTSLR", "FBRiemannTSLR", "CSPLDA", "ERPsLDA", "XdawnTSLR", "TorchNetDecoder", "FlatLR",
    "ChannelSelected", "contiguous_folds", "DEFAULT_ALPHAS", "FILTER_BANK",
]
