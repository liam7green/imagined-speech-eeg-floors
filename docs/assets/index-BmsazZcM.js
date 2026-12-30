(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const r of document.querySelectorAll('link[rel="modulepreload"]'))n(r);new MutationObserver(r=>{for(const s of r)if(s.type==="childList")for(const o of s.addedNodes)o.tagName==="LINK"&&o.rel==="modulepreload"&&n(o)}).observe(document,{childList:!0,subtree:!0});function t(r){const s={};return r.integrity&&(s.integrity=r.integrity),r.referrerPolicy&&(s.referrerPolicy=r.referrerPolicy),r.crossOrigin==="use-credentials"?s.credentials="include":r.crossOrigin==="anonymous"?s.credentials="omit":s.credentials="same-origin",s}function n(r){if(r.ep)return;r.ep=!0;const s=t(r);fetch(r.href,s)}})();/**
 * @license
 * Copyright 2010-2024 Three.js Authors
 * SPDX-License-Identifier: MIT
 */const Kr="170",lo=0,fs=1,co=2,ga=1,uo=2,Qt=3,E0=0,xt=1,t0=2,M0=0,an=1,pi=2,ps=3,ms=4,ho=5,I0=100,fo=101,po=102,mo=103,go=104,_o=200,vo=201,xo=202,Mo=203,sr=204,ar=205,So=206,Eo=207,yo=208,bo=209,To=210,Ao=211,wo=212,Ro=213,Co=214,or=0,lr=1,cr=2,cn=3,ur=4,hr=5,dr=6,fr=7,_a=0,Po=1,Lo=2,S0=0,Do=1,Uo=2,Io=3,No=4,Fo=5,Oo=6,Bo=7,va=300,un=301,hn=302,pr=303,mr=304,xi=306,gr=1e3,F0=1001,_r=1002,zt=1003,zo=1004,zn=1005,Vt=1006,Ri=1007,O0=1008,o0=1009,xa=1010,Ma=1011,Pn=1012,Zr=1013,z0=1014,n0=1015,Ln=1016,jr=1017,Jr=1018,dn=1020,Sa=35902,Ea=1021,ya=1022,Bt=1023,ba=1024,Ta=1025,on=1026,fn=1027,Aa=1028,Qr=1029,wa=1030,es=1031,ts=1033,li=33776,ci=33777,ui=33778,hi=33779,vr=35840,xr=35841,Mr=35842,Sr=35843,Er=36196,yr=37492,br=37496,Tr=37808,Ar=37809,wr=37810,Rr=37811,Cr=37812,Pr=37813,Lr=37814,Dr=37815,Ur=37816,Ir=37817,Nr=37818,Fr=37819,Or=37820,Br=37821,di=36492,zr=36494,Hr=36495,Ra=36283,Gr=36284,Vr=36285,kr=36286,Ho=3200,Go=3201,Vo=0,ko=1,x0="",Ct="srgb",mn="srgb-linear",Mi="linear",Ye="srgb",V0=7680,gs=519,Wo=512,Xo=513,qo=514,Ca=515,Yo=516,$o=517,Ko=518,Zo=519,_s=35044,vs="300 es",i0=2e3,mi=2001;class gn{addEventListener(e,t){this._listeners===void 0&&(this._listeners={});const n=this._listeners;n[e]===void 0&&(n[e]=[]),n[e].indexOf(t)===-1&&n[e].push(t)}hasEventListener(e,t){if(this._listeners===void 0)return!1;const n=this._listeners;return n[e]!==void 0&&n[e].indexOf(t)!==-1}removeEventListener(e,t){if(this._listeners===void 0)return;const r=this._listeners[e];if(r!==void 0){const s=r.indexOf(t);s!==-1&&r.splice(s,1)}}dispatchEvent(e){if(this._listeners===void 0)return;const n=this._listeners[e.type];if(n!==void 0){e.target=this;const r=n.slice(0);for(let s=0,o=r.length;s<o;s++)r[s].call(this,e);e.target=null}}}const ht=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"],Ci=Math.PI/180,Wr=180/Math.PI;function Dn(){const i=Math.random()*4294967295|0,e=Math.random()*4294967295|0,t=Math.random()*4294967295|0,n=Math.random()*4294967295|0;return(ht[i&255]+ht[i>>8&255]+ht[i>>16&255]+ht[i>>24&255]+"-"+ht[e&255]+ht[e>>8&255]+"-"+ht[e>>16&15|64]+ht[e>>24&255]+"-"+ht[t&63|128]+ht[t>>8&255]+"-"+ht[t>>16&255]+ht[t>>24&255]+ht[n&255]+ht[n>>8&255]+ht[n>>16&255]+ht[n>>24&255]).toLowerCase()}function vt(i,e,t){return Math.max(e,Math.min(t,i))}function jo(i,e){return(i%e+e)%e}function Pi(i,e,t){return(1-t)*i+t*e}function Sn(i,e){switch(e.constructor){case Float32Array:return i;case Uint32Array:return i/4294967295;case Uint16Array:return i/65535;case Uint8Array:return i/255;case Int32Array:return Math.max(i/2147483647,-1);case Int16Array:return Math.max(i/32767,-1);case Int8Array:return Math.max(i/127,-1);default:throw new Error("Invalid component type.")}}function _t(i,e){switch(e.constructor){case Float32Array:return i;case Uint32Array:return Math.round(i*4294967295);case Uint16Array:return Math.round(i*65535);case Uint8Array:return Math.round(i*255);case Int32Array:return Math.round(i*2147483647);case Int16Array:return Math.round(i*32767);case Int8Array:return Math.round(i*127);default:throw new Error("Invalid component type.")}}class Ke{constructor(e=0,t=0){Ke.prototype.isVector2=!0,this.x=e,this.y=t}get width(){return this.x}set width(e){this.x=e}get height(){return this.y}set height(e){this.y=e}set(e,t){return this.x=e,this.y=t,this}setScalar(e){return this.x=e,this.y=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y)}copy(e){return this.x=e.x,this.y=e.y,this}add(e){return this.x+=e.x,this.y+=e.y,this}addScalar(e){return this.x+=e,this.y+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this}subScalar(e){return this.x-=e,this.y-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this}multiply(e){return this.x*=e.x,this.y*=e.y,this}multiplyScalar(e){return this.x*=e,this.y*=e,this}divide(e){return this.x/=e.x,this.y/=e.y,this}divideScalar(e){return this.multiplyScalar(1/e)}applyMatrix3(e){const t=this.x,n=this.y,r=e.elements;return this.x=r[0]*t+r[3]*n+r[6],this.y=r[1]*t+r[4]*n+r[7],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this}clamp(e,t){return this.x=Math.max(e.x,Math.min(t.x,this.x)),this.y=Math.max(e.y,Math.min(t.y,this.y)),this}clampScalar(e,t){return this.x=Math.max(e,Math.min(t,this.x)),this.y=Math.max(e,Math.min(t,this.y)),this}clampLength(e,t){const n=this.length();return this.divideScalar(n||1).multiplyScalar(Math.max(e,Math.min(t,n)))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(e){return this.x*e.x+this.y*e.y}cross(e){return this.x*e.y-this.y*e.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(e){const t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;const n=this.dot(e)/t;return Math.acos(vt(n,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const t=this.x-e.x,n=this.y-e.y;return t*t+n*n}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this}equals(e){return e.x===this.x&&e.y===this.y}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this}rotateAround(e,t){const n=Math.cos(t),r=Math.sin(t),s=this.x-e.x,o=this.y-e.y;return this.x=s*n-o*r+e.x,this.y=s*r+o*n+e.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}}class Pe{constructor(e,t,n,r,s,o,a,l,u){Pe.prototype.isMatrix3=!0,this.elements=[1,0,0,0,1,0,0,0,1],e!==void 0&&this.set(e,t,n,r,s,o,a,l,u)}set(e,t,n,r,s,o,a,l,u){const h=this.elements;return h[0]=e,h[1]=r,h[2]=a,h[3]=t,h[4]=s,h[5]=l,h[6]=n,h[7]=o,h[8]=u,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(e){const t=this.elements,n=e.elements;return t[0]=n[0],t[1]=n[1],t[2]=n[2],t[3]=n[3],t[4]=n[4],t[5]=n[5],t[6]=n[6],t[7]=n[7],t[8]=n[8],this}extractBasis(e,t,n){return e.setFromMatrix3Column(this,0),t.setFromMatrix3Column(this,1),n.setFromMatrix3Column(this,2),this}setFromMatrix4(e){const t=e.elements;return this.set(t[0],t[4],t[8],t[1],t[5],t[9],t[2],t[6],t[10]),this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){const n=e.elements,r=t.elements,s=this.elements,o=n[0],a=n[3],l=n[6],u=n[1],h=n[4],f=n[7],d=n[2],m=n[5],g=n[8],M=r[0],p=r[3],c=r[6],b=r[1],y=r[4],E=r[7],I=r[2],R=r[5],A=r[8];return s[0]=o*M+a*b+l*I,s[3]=o*p+a*y+l*R,s[6]=o*c+a*E+l*A,s[1]=u*M+h*b+f*I,s[4]=u*p+h*y+f*R,s[7]=u*c+h*E+f*A,s[2]=d*M+m*b+g*I,s[5]=d*p+m*y+g*R,s[8]=d*c+m*E+g*A,this}multiplyScalar(e){const t=this.elements;return t[0]*=e,t[3]*=e,t[6]*=e,t[1]*=e,t[4]*=e,t[7]*=e,t[2]*=e,t[5]*=e,t[8]*=e,this}determinant(){const e=this.elements,t=e[0],n=e[1],r=e[2],s=e[3],o=e[4],a=e[5],l=e[6],u=e[7],h=e[8];return t*o*h-t*a*u-n*s*h+n*a*l+r*s*u-r*o*l}invert(){const e=this.elements,t=e[0],n=e[1],r=e[2],s=e[3],o=e[4],a=e[5],l=e[6],u=e[7],h=e[8],f=h*o-a*u,d=a*l-h*s,m=u*s-o*l,g=t*f+n*d+r*m;if(g===0)return this.set(0,0,0,0,0,0,0,0,0);const M=1/g;return e[0]=f*M,e[1]=(r*u-h*n)*M,e[2]=(a*n-r*o)*M,e[3]=d*M,e[4]=(h*t-r*l)*M,e[5]=(r*s-a*t)*M,e[6]=m*M,e[7]=(n*l-u*t)*M,e[8]=(o*t-n*s)*M,this}transpose(){let e;const t=this.elements;return e=t[1],t[1]=t[3],t[3]=e,e=t[2],t[2]=t[6],t[6]=e,e=t[5],t[5]=t[7],t[7]=e,this}getNormalMatrix(e){return this.setFromMatrix4(e).invert().transpose()}transposeIntoArray(e){const t=this.elements;return e[0]=t[0],e[1]=t[3],e[2]=t[6],e[3]=t[1],e[4]=t[4],e[5]=t[7],e[6]=t[2],e[7]=t[5],e[8]=t[8],this}setUvTransform(e,t,n,r,s,o,a){const l=Math.cos(s),u=Math.sin(s);return this.set(n*l,n*u,-n*(l*o+u*a)+o+e,-r*u,r*l,-r*(-u*o+l*a)+a+t,0,0,1),this}scale(e,t){return this.premultiply(Li.makeScale(e,t)),this}rotate(e){return this.premultiply(Li.makeRotation(-e)),this}translate(e,t){return this.premultiply(Li.makeTranslation(e,t)),this}makeTranslation(e,t){return e.isVector2?this.set(1,0,e.x,0,1,e.y,0,0,1):this.set(1,0,e,0,1,t,0,0,1),this}makeRotation(e){const t=Math.cos(e),n=Math.sin(e);return this.set(t,-n,0,n,t,0,0,0,1),this}makeScale(e,t){return this.set(e,0,0,0,t,0,0,0,1),this}equals(e){const t=this.elements,n=e.elements;for(let r=0;r<9;r++)if(t[r]!==n[r])return!1;return!0}fromArray(e,t=0){for(let n=0;n<9;n++)this.elements[n]=e[n+t];return this}toArray(e=[],t=0){const n=this.elements;return e[t]=n[0],e[t+1]=n[1],e[t+2]=n[2],e[t+3]=n[3],e[t+4]=n[4],e[t+5]=n[5],e[t+6]=n[6],e[t+7]=n[7],e[t+8]=n[8],e}clone(){return new this.constructor().fromArray(this.elements)}}const Li=new Pe;function Pa(i){for(let e=i.length-1;e>=0;--e)if(i[e]>=65535)return!0;return!1}function gi(i){return document.createElementNS("http://www.w3.org/1999/xhtml",i)}function Jo(){const i=gi("canvas");return i.style.display="block",i}const xs={};function wn(i){i in xs||(xs[i]=!0,console.warn(i))}function Qo(i,e,t){return new Promise(function(n,r){function s(){switch(i.clientWaitSync(e,i.SYNC_FLUSH_COMMANDS_BIT,0)){case i.WAIT_FAILED:r();break;case i.TIMEOUT_EXPIRED:setTimeout(s,t);break;default:n()}}setTimeout(s,t)})}function el(i){const e=i.elements;e[2]=.5*e[2]+.5*e[3],e[6]=.5*e[6]+.5*e[7],e[10]=.5*e[10]+.5*e[11],e[14]=.5*e[14]+.5*e[15]}function tl(i){const e=i.elements;e[11]===-1?(e[10]=-e[10]-1,e[14]=-e[14]):(e[10]=-e[10],e[14]=-e[14]+1)}const He={enabled:!0,workingColorSpace:mn,spaces:{},convert:function(i,e,t){return this.enabled===!1||e===t||!e||!t||(this.spaces[e].transfer===Ye&&(i.r=a0(i.r),i.g=a0(i.g),i.b=a0(i.b)),this.spaces[e].primaries!==this.spaces[t].primaries&&(i.applyMatrix3(this.spaces[e].toXYZ),i.applyMatrix3(this.spaces[t].fromXYZ)),this.spaces[t].transfer===Ye&&(i.r=ln(i.r),i.g=ln(i.g),i.b=ln(i.b))),i},fromWorkingColorSpace:function(i,e){return this.convert(i,this.workingColorSpace,e)},toWorkingColorSpace:function(i,e){return this.convert(i,e,this.workingColorSpace)},getPrimaries:function(i){return this.spaces[i].primaries},getTransfer:function(i){return i===x0?Mi:this.spaces[i].transfer},getLuminanceCoefficients:function(i,e=this.workingColorSpace){return i.fromArray(this.spaces[e].luminanceCoefficients)},define:function(i){Object.assign(this.spaces,i)},_getMatrix:function(i,e,t){return i.copy(this.spaces[e].toXYZ).multiply(this.spaces[t].fromXYZ)},_getDrawingBufferColorSpace:function(i){return this.spaces[i].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(i=this.workingColorSpace){return this.spaces[i].workingColorSpaceConfig.unpackColorSpace}};function a0(i){return i<.04045?i*.0773993808:Math.pow(i*.9478672986+.0521327014,2.4)}function ln(i){return i<.0031308?i*12.92:1.055*Math.pow(i,.41666)-.055}const Ms=[.64,.33,.3,.6,.15,.06],Ss=[.2126,.7152,.0722],Es=[.3127,.329],ys=new Pe().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),bs=new Pe().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);He.define({[mn]:{primaries:Ms,whitePoint:Es,transfer:Mi,toXYZ:ys,fromXYZ:bs,luminanceCoefficients:Ss,workingColorSpaceConfig:{unpackColorSpace:Ct},outputColorSpaceConfig:{drawingBufferColorSpace:Ct}},[Ct]:{primaries:Ms,whitePoint:Es,transfer:Ye,toXYZ:ys,fromXYZ:bs,luminanceCoefficients:Ss,outputColorSpaceConfig:{drawingBufferColorSpace:Ct}}});let k0;class nl{static getDataURL(e){if(/^data:/i.test(e.src)||typeof HTMLCanvasElement>"u")return e.src;let t;if(e instanceof HTMLCanvasElement)t=e;else{k0===void 0&&(k0=gi("canvas")),k0.width=e.width,k0.height=e.height;const n=k0.getContext("2d");e instanceof ImageData?n.putImageData(e,0,0):n.drawImage(e,0,0,e.width,e.height),t=k0}return t.width>2048||t.height>2048?(console.warn("THREE.ImageUtils.getDataURL: Image converted to jpg for performance reasons",e),t.toDataURL("image/jpeg",.6)):t.toDataURL("image/png")}static sRGBToLinear(e){if(typeof HTMLImageElement<"u"&&e instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&e instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&e instanceof ImageBitmap){const t=gi("canvas");t.width=e.width,t.height=e.height;const n=t.getContext("2d");n.drawImage(e,0,0,e.width,e.height);const r=n.getImageData(0,0,e.width,e.height),s=r.data;for(let o=0;o<s.length;o++)s[o]=a0(s[o]/255)*255;return n.putImageData(r,0,0),t}else if(e.data){const t=e.data.slice(0);for(let n=0;n<t.length;n++)t instanceof Uint8Array||t instanceof Uint8ClampedArray?t[n]=Math.floor(a0(t[n]/255)*255):t[n]=a0(t[n]);return{data:t,width:e.width,height:e.height}}else return console.warn("THREE.ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),e}}let il=0;class La{constructor(e=null){this.isSource=!0,Object.defineProperty(this,"id",{value:il++}),this.uuid=Dn(),this.data=e,this.dataReady=!0,this.version=0}set needsUpdate(e){e===!0&&this.version++}toJSON(e){const t=e===void 0||typeof e=="string";if(!t&&e.images[this.uuid]!==void 0)return e.images[this.uuid];const n={uuid:this.uuid,url:""},r=this.data;if(r!==null){let s;if(Array.isArray(r)){s=[];for(let o=0,a=r.length;o<a;o++)r[o].isDataTexture?s.push(Di(r[o].image)):s.push(Di(r[o]))}else s=Di(r);n.url=s}return t||(e.images[this.uuid]=n),n}}function Di(i){return typeof HTMLImageElement<"u"&&i instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&i instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&i instanceof ImageBitmap?nl.getDataURL(i):i.data?{data:Array.from(i.data),width:i.width,height:i.height,type:i.data.constructor.name}:(console.warn("THREE.Texture: Unable to serialize Texture."),{})}let rl=0;class Mt extends gn{constructor(e=Mt.DEFAULT_IMAGE,t=Mt.DEFAULT_MAPPING,n=F0,r=F0,s=Vt,o=O0,a=Bt,l=o0,u=Mt.DEFAULT_ANISOTROPY,h=x0){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:rl++}),this.uuid=Dn(),this.name="",this.source=new La(e),this.mipmaps=[],this.mapping=t,this.channel=0,this.wrapS=n,this.wrapT=r,this.magFilter=s,this.minFilter=o,this.anisotropy=u,this.format=a,this.internalFormat=null,this.type=l,this.offset=new Ke(0,0),this.repeat=new Ke(1,1),this.center=new Ke(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new Pe,this.generateMipmaps=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=h,this.userData={},this.version=0,this.onUpdate=null,this.isRenderTargetTexture=!1,this.pmremVersion=0}get image(){return this.source.data}set image(e=null){this.source.data=e}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}clone(){return new this.constructor().copy(this)}copy(e){return this.name=e.name,this.source=e.source,this.mipmaps=e.mipmaps.slice(0),this.mapping=e.mapping,this.channel=e.channel,this.wrapS=e.wrapS,this.wrapT=e.wrapT,this.magFilter=e.magFilter,this.minFilter=e.minFilter,this.anisotropy=e.anisotropy,this.format=e.format,this.internalFormat=e.internalFormat,this.type=e.type,this.offset.copy(e.offset),this.repeat.copy(e.repeat),this.center.copy(e.center),this.rotation=e.rotation,this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrix.copy(e.matrix),this.generateMipmaps=e.generateMipmaps,this.premultiplyAlpha=e.premultiplyAlpha,this.flipY=e.flipY,this.unpackAlignment=e.unpackAlignment,this.colorSpace=e.colorSpace,this.userData=JSON.parse(JSON.stringify(e.userData)),this.needsUpdate=!0,this}toJSON(e){const t=e===void 0||typeof e=="string";if(!t&&e.textures[this.uuid]!==void 0)return e.textures[this.uuid];const n={metadata:{version:4.6,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(e).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(n.userData=this.userData),t||(e.textures[this.uuid]=n),n}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(e){if(this.mapping!==va)return e;if(e.applyMatrix3(this.matrix),e.x<0||e.x>1)switch(this.wrapS){case gr:e.x=e.x-Math.floor(e.x);break;case F0:e.x=e.x<0?0:1;break;case _r:Math.abs(Math.floor(e.x)%2)===1?e.x=Math.ceil(e.x)-e.x:e.x=e.x-Math.floor(e.x);break}if(e.y<0||e.y>1)switch(this.wrapT){case gr:e.y=e.y-Math.floor(e.y);break;case F0:e.y=e.y<0?0:1;break;case _r:Math.abs(Math.floor(e.y)%2)===1?e.y=Math.ceil(e.y)-e.y:e.y=e.y-Math.floor(e.y);break}return this.flipY&&(e.y=1-e.y),e}set needsUpdate(e){e===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(e){e===!0&&this.pmremVersion++}}Mt.DEFAULT_IMAGE=null;Mt.DEFAULT_MAPPING=va;Mt.DEFAULT_ANISOTROPY=1;class rt{constructor(e=0,t=0,n=0,r=1){rt.prototype.isVector4=!0,this.x=e,this.y=t,this.z=n,this.w=r}get width(){return this.z}set width(e){this.z=e}get height(){return this.w}set height(e){this.w=e}set(e,t,n,r){return this.x=e,this.y=t,this.z=n,this.w=r,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this.w=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setW(e){return this.w=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;case 3:this.w=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this.w=e.w!==void 0?e.w:1,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this.w+=e.w,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this.w+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this.w=e.w+t.w,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this.w+=e.w*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this.w-=e.w,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this.w-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this.w=e.w-t.w,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this.w*=e.w,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this.w*=e,this}applyMatrix4(e){const t=this.x,n=this.y,r=this.z,s=this.w,o=e.elements;return this.x=o[0]*t+o[4]*n+o[8]*r+o[12]*s,this.y=o[1]*t+o[5]*n+o[9]*r+o[13]*s,this.z=o[2]*t+o[6]*n+o[10]*r+o[14]*s,this.w=o[3]*t+o[7]*n+o[11]*r+o[15]*s,this}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this.w/=e.w,this}divideScalar(e){return this.multiplyScalar(1/e)}setAxisAngleFromQuaternion(e){this.w=2*Math.acos(e.w);const t=Math.sqrt(1-e.w*e.w);return t<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=e.x/t,this.y=e.y/t,this.z=e.z/t),this}setAxisAngleFromRotationMatrix(e){let t,n,r,s;const l=e.elements,u=l[0],h=l[4],f=l[8],d=l[1],m=l[5],g=l[9],M=l[2],p=l[6],c=l[10];if(Math.abs(h-d)<.01&&Math.abs(f-M)<.01&&Math.abs(g-p)<.01){if(Math.abs(h+d)<.1&&Math.abs(f+M)<.1&&Math.abs(g+p)<.1&&Math.abs(u+m+c-3)<.1)return this.set(1,0,0,0),this;t=Math.PI;const y=(u+1)/2,E=(m+1)/2,I=(c+1)/2,R=(h+d)/4,A=(f+M)/4,C=(g+p)/4;return y>E&&y>I?y<.01?(n=0,r=.707106781,s=.707106781):(n=Math.sqrt(y),r=R/n,s=A/n):E>I?E<.01?(n=.707106781,r=0,s=.707106781):(r=Math.sqrt(E),n=R/r,s=C/r):I<.01?(n=.707106781,r=.707106781,s=0):(s=Math.sqrt(I),n=A/s,r=C/s),this.set(n,r,s,t),this}let b=Math.sqrt((p-g)*(p-g)+(f-M)*(f-M)+(d-h)*(d-h));return Math.abs(b)<.001&&(b=1),this.x=(p-g)/b,this.y=(f-M)/b,this.z=(d-h)/b,this.w=Math.acos((u+m+c-1)/2),this}setFromMatrixPosition(e){const t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this.w=t[15],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this.w=Math.min(this.w,e.w),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this.w=Math.max(this.w,e.w),this}clamp(e,t){return this.x=Math.max(e.x,Math.min(t.x,this.x)),this.y=Math.max(e.y,Math.min(t.y,this.y)),this.z=Math.max(e.z,Math.min(t.z,this.z)),this.w=Math.max(e.w,Math.min(t.w,this.w)),this}clampScalar(e,t){return this.x=Math.max(e,Math.min(t,this.x)),this.y=Math.max(e,Math.min(t,this.y)),this.z=Math.max(e,Math.min(t,this.z)),this.w=Math.max(e,Math.min(t,this.w)),this}clampLength(e,t){const n=this.length();return this.divideScalar(n||1).multiplyScalar(Math.max(e,Math.min(t,n)))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z+this.w*e.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this.w+=(e.w-this.w)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this.z=e.z+(t.z-e.z)*n,this.w=e.w+(t.w-e.w)*n,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z&&e.w===this.w}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this.w=e[t+3],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e[t+3]=this.w,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this.w=e.getW(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}}class sl extends gn{constructor(e=1,t=1,n={}){super(),this.isRenderTarget=!0,this.width=e,this.height=t,this.depth=1,this.scissor=new rt(0,0,e,t),this.scissorTest=!1,this.viewport=new rt(0,0,e,t);const r={width:e,height:t,depth:1};n=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:Vt,depthBuffer:!0,stencilBuffer:!1,resolveDepthBuffer:!0,resolveStencilBuffer:!0,depthTexture:null,samples:0,count:1},n);const s=new Mt(r,n.mapping,n.wrapS,n.wrapT,n.magFilter,n.minFilter,n.format,n.type,n.anisotropy,n.colorSpace);s.flipY=!1,s.generateMipmaps=n.generateMipmaps,s.internalFormat=n.internalFormat,this.textures=[];const o=n.count;for(let a=0;a<o;a++)this.textures[a]=s.clone(),this.textures[a].isRenderTargetTexture=!0;this.depthBuffer=n.depthBuffer,this.stencilBuffer=n.stencilBuffer,this.resolveDepthBuffer=n.resolveDepthBuffer,this.resolveStencilBuffer=n.resolveStencilBuffer,this.depthTexture=n.depthTexture,this.samples=n.samples}get texture(){return this.textures[0]}set texture(e){this.textures[0]=e}setSize(e,t,n=1){if(this.width!==e||this.height!==t||this.depth!==n){this.width=e,this.height=t,this.depth=n;for(let r=0,s=this.textures.length;r<s;r++)this.textures[r].image.width=e,this.textures[r].image.height=t,this.textures[r].image.depth=n;this.dispose()}this.viewport.set(0,0,e,t),this.scissor.set(0,0,e,t)}clone(){return new this.constructor().copy(this)}copy(e){this.width=e.width,this.height=e.height,this.depth=e.depth,this.scissor.copy(e.scissor),this.scissorTest=e.scissorTest,this.viewport.copy(e.viewport),this.textures.length=0;for(let n=0,r=e.textures.length;n<r;n++)this.textures[n]=e.textures[n].clone(),this.textures[n].isRenderTargetTexture=!0;const t=Object.assign({},e.texture.image);return this.texture.source=new La(t),this.depthBuffer=e.depthBuffer,this.stencilBuffer=e.stencilBuffer,this.resolveDepthBuffer=e.resolveDepthBuffer,this.resolveStencilBuffer=e.resolveStencilBuffer,e.depthTexture!==null&&(this.depthTexture=e.depthTexture.clone()),this.samples=e.samples,this}dispose(){this.dispatchEvent({type:"dispose"})}}class H0 extends sl{constructor(e=1,t=1,n={}){super(e,t,n),this.isWebGLRenderTarget=!0}}class Da extends Mt{constructor(e=null,t=1,n=1,r=1){super(null),this.isDataArrayTexture=!0,this.image={data:e,width:t,height:n,depth:r},this.magFilter=zt,this.minFilter=zt,this.wrapR=F0,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}addLayerUpdate(e){this.layerUpdates.add(e)}clearLayerUpdates(){this.layerUpdates.clear()}}class al extends Mt{constructor(e=null,t=1,n=1,r=1){super(null),this.isData3DTexture=!0,this.image={data:e,width:t,height:n,depth:r},this.magFilter=zt,this.minFilter=zt,this.wrapR=F0,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}class Un{constructor(e=0,t=0,n=0,r=1){this.isQuaternion=!0,this._x=e,this._y=t,this._z=n,this._w=r}static slerpFlat(e,t,n,r,s,o,a){let l=n[r+0],u=n[r+1],h=n[r+2],f=n[r+3];const d=s[o+0],m=s[o+1],g=s[o+2],M=s[o+3];if(a===0){e[t+0]=l,e[t+1]=u,e[t+2]=h,e[t+3]=f;return}if(a===1){e[t+0]=d,e[t+1]=m,e[t+2]=g,e[t+3]=M;return}if(f!==M||l!==d||u!==m||h!==g){let p=1-a;const c=l*d+u*m+h*g+f*M,b=c>=0?1:-1,y=1-c*c;if(y>Number.EPSILON){const I=Math.sqrt(y),R=Math.atan2(I,c*b);p=Math.sin(p*R)/I,a=Math.sin(a*R)/I}const E=a*b;if(l=l*p+d*E,u=u*p+m*E,h=h*p+g*E,f=f*p+M*E,p===1-a){const I=1/Math.sqrt(l*l+u*u+h*h+f*f);l*=I,u*=I,h*=I,f*=I}}e[t]=l,e[t+1]=u,e[t+2]=h,e[t+3]=f}static multiplyQuaternionsFlat(e,t,n,r,s,o){const a=n[r],l=n[r+1],u=n[r+2],h=n[r+3],f=s[o],d=s[o+1],m=s[o+2],g=s[o+3];return e[t]=a*g+h*f+l*m-u*d,e[t+1]=l*g+h*d+u*f-a*m,e[t+2]=u*g+h*m+a*d-l*f,e[t+3]=h*g-a*f-l*d-u*m,e}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get w(){return this._w}set w(e){this._w=e,this._onChangeCallback()}set(e,t,n,r){return this._x=e,this._y=t,this._z=n,this._w=r,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(e){return this._x=e.x,this._y=e.y,this._z=e.z,this._w=e.w,this._onChangeCallback(),this}setFromEuler(e,t=!0){const n=e._x,r=e._y,s=e._z,o=e._order,a=Math.cos,l=Math.sin,u=a(n/2),h=a(r/2),f=a(s/2),d=l(n/2),m=l(r/2),g=l(s/2);switch(o){case"XYZ":this._x=d*h*f+u*m*g,this._y=u*m*f-d*h*g,this._z=u*h*g+d*m*f,this._w=u*h*f-d*m*g;break;case"YXZ":this._x=d*h*f+u*m*g,this._y=u*m*f-d*h*g,this._z=u*h*g-d*m*f,this._w=u*h*f+d*m*g;break;case"ZXY":this._x=d*h*f-u*m*g,this._y=u*m*f+d*h*g,this._z=u*h*g+d*m*f,this._w=u*h*f-d*m*g;break;case"ZYX":this._x=d*h*f-u*m*g,this._y=u*m*f+d*h*g,this._z=u*h*g-d*m*f,this._w=u*h*f+d*m*g;break;case"YZX":this._x=d*h*f+u*m*g,this._y=u*m*f+d*h*g,this._z=u*h*g-d*m*f,this._w=u*h*f-d*m*g;break;case"XZY":this._x=d*h*f-u*m*g,this._y=u*m*f-d*h*g,this._z=u*h*g+d*m*f,this._w=u*h*f+d*m*g;break;default:console.warn("THREE.Quaternion: .setFromEuler() encountered an unknown order: "+o)}return t===!0&&this._onChangeCallback(),this}setFromAxisAngle(e,t){const n=t/2,r=Math.sin(n);return this._x=e.x*r,this._y=e.y*r,this._z=e.z*r,this._w=Math.cos(n),this._onChangeCallback(),this}setFromRotationMatrix(e){const t=e.elements,n=t[0],r=t[4],s=t[8],o=t[1],a=t[5],l=t[9],u=t[2],h=t[6],f=t[10],d=n+a+f;if(d>0){const m=.5/Math.sqrt(d+1);this._w=.25/m,this._x=(h-l)*m,this._y=(s-u)*m,this._z=(o-r)*m}else if(n>a&&n>f){const m=2*Math.sqrt(1+n-a-f);this._w=(h-l)/m,this._x=.25*m,this._y=(r+o)/m,this._z=(s+u)/m}else if(a>f){const m=2*Math.sqrt(1+a-n-f);this._w=(s-u)/m,this._x=(r+o)/m,this._y=.25*m,this._z=(l+h)/m}else{const m=2*Math.sqrt(1+f-n-a);this._w=(o-r)/m,this._x=(s+u)/m,this._y=(l+h)/m,this._z=.25*m}return this._onChangeCallback(),this}setFromUnitVectors(e,t){let n=e.dot(t)+1;return n<Number.EPSILON?(n=0,Math.abs(e.x)>Math.abs(e.z)?(this._x=-e.y,this._y=e.x,this._z=0,this._w=n):(this._x=0,this._y=-e.z,this._z=e.y,this._w=n)):(this._x=e.y*t.z-e.z*t.y,this._y=e.z*t.x-e.x*t.z,this._z=e.x*t.y-e.y*t.x,this._w=n),this.normalize()}angleTo(e){return 2*Math.acos(Math.abs(vt(this.dot(e),-1,1)))}rotateTowards(e,t){const n=this.angleTo(e);if(n===0)return this;const r=Math.min(1,t/n);return this.slerp(e,r),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(e){return this._x*e._x+this._y*e._y+this._z*e._z+this._w*e._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let e=this.length();return e===0?(this._x=0,this._y=0,this._z=0,this._w=1):(e=1/e,this._x=this._x*e,this._y=this._y*e,this._z=this._z*e,this._w=this._w*e),this._onChangeCallback(),this}multiply(e){return this.multiplyQuaternions(this,e)}premultiply(e){return this.multiplyQuaternions(e,this)}multiplyQuaternions(e,t){const n=e._x,r=e._y,s=e._z,o=e._w,a=t._x,l=t._y,u=t._z,h=t._w;return this._x=n*h+o*a+r*u-s*l,this._y=r*h+o*l+s*a-n*u,this._z=s*h+o*u+n*l-r*a,this._w=o*h-n*a-r*l-s*u,this._onChangeCallback(),this}slerp(e,t){if(t===0)return this;if(t===1)return this.copy(e);const n=this._x,r=this._y,s=this._z,o=this._w;let a=o*e._w+n*e._x+r*e._y+s*e._z;if(a<0?(this._w=-e._w,this._x=-e._x,this._y=-e._y,this._z=-e._z,a=-a):this.copy(e),a>=1)return this._w=o,this._x=n,this._y=r,this._z=s,this;const l=1-a*a;if(l<=Number.EPSILON){const m=1-t;return this._w=m*o+t*this._w,this._x=m*n+t*this._x,this._y=m*r+t*this._y,this._z=m*s+t*this._z,this.normalize(),this}const u=Math.sqrt(l),h=Math.atan2(u,a),f=Math.sin((1-t)*h)/u,d=Math.sin(t*h)/u;return this._w=o*f+this._w*d,this._x=n*f+this._x*d,this._y=r*f+this._y*d,this._z=s*f+this._z*d,this._onChangeCallback(),this}slerpQuaternions(e,t,n){return this.copy(e).slerp(t,n)}random(){const e=2*Math.PI*Math.random(),t=2*Math.PI*Math.random(),n=Math.random(),r=Math.sqrt(1-n),s=Math.sqrt(n);return this.set(r*Math.sin(e),r*Math.cos(e),s*Math.sin(t),s*Math.cos(t))}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._w===this._w}fromArray(e,t=0){return this._x=e[t],this._y=e[t+1],this._z=e[t+2],this._w=e[t+3],this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._w,e}fromBufferAttribute(e,t){return this._x=e.getX(t),this._y=e.getY(t),this._z=e.getZ(t),this._w=e.getW(t),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}}class F{constructor(e=0,t=0,n=0){F.prototype.isVector3=!0,this.x=e,this.y=t,this.z=n}set(e,t,n){return n===void 0&&(n=this.z),this.x=e,this.y=t,this.z=n,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this}multiplyVectors(e,t){return this.x=e.x*t.x,this.y=e.y*t.y,this.z=e.z*t.z,this}applyEuler(e){return this.applyQuaternion(Ts.setFromEuler(e))}applyAxisAngle(e,t){return this.applyQuaternion(Ts.setFromAxisAngle(e,t))}applyMatrix3(e){const t=this.x,n=this.y,r=this.z,s=e.elements;return this.x=s[0]*t+s[3]*n+s[6]*r,this.y=s[1]*t+s[4]*n+s[7]*r,this.z=s[2]*t+s[5]*n+s[8]*r,this}applyNormalMatrix(e){return this.applyMatrix3(e).normalize()}applyMatrix4(e){const t=this.x,n=this.y,r=this.z,s=e.elements,o=1/(s[3]*t+s[7]*n+s[11]*r+s[15]);return this.x=(s[0]*t+s[4]*n+s[8]*r+s[12])*o,this.y=(s[1]*t+s[5]*n+s[9]*r+s[13])*o,this.z=(s[2]*t+s[6]*n+s[10]*r+s[14])*o,this}applyQuaternion(e){const t=this.x,n=this.y,r=this.z,s=e.x,o=e.y,a=e.z,l=e.w,u=2*(o*r-a*n),h=2*(a*t-s*r),f=2*(s*n-o*t);return this.x=t+l*u+o*f-a*h,this.y=n+l*h+a*u-s*f,this.z=r+l*f+s*h-o*u,this}project(e){return this.applyMatrix4(e.matrixWorldInverse).applyMatrix4(e.projectionMatrix)}unproject(e){return this.applyMatrix4(e.projectionMatrixInverse).applyMatrix4(e.matrixWorld)}transformDirection(e){const t=this.x,n=this.y,r=this.z,s=e.elements;return this.x=s[0]*t+s[4]*n+s[8]*r,this.y=s[1]*t+s[5]*n+s[9]*r,this.z=s[2]*t+s[6]*n+s[10]*r,this.normalize()}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this}divideScalar(e){return this.multiplyScalar(1/e)}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this}clamp(e,t){return this.x=Math.max(e.x,Math.min(t.x,this.x)),this.y=Math.max(e.y,Math.min(t.y,this.y)),this.z=Math.max(e.z,Math.min(t.z,this.z)),this}clampScalar(e,t){return this.x=Math.max(e,Math.min(t,this.x)),this.y=Math.max(e,Math.min(t,this.y)),this.z=Math.max(e,Math.min(t,this.z)),this}clampLength(e,t){const n=this.length();return this.divideScalar(n||1).multiplyScalar(Math.max(e,Math.min(t,n)))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this.z=e.z+(t.z-e.z)*n,this}cross(e){return this.crossVectors(this,e)}crossVectors(e,t){const n=e.x,r=e.y,s=e.z,o=t.x,a=t.y,l=t.z;return this.x=r*l-s*a,this.y=s*o-n*l,this.z=n*a-r*o,this}projectOnVector(e){const t=e.lengthSq();if(t===0)return this.set(0,0,0);const n=e.dot(this)/t;return this.copy(e).multiplyScalar(n)}projectOnPlane(e){return Ui.copy(this).projectOnVector(e),this.sub(Ui)}reflect(e){return this.sub(Ui.copy(e).multiplyScalar(2*this.dot(e)))}angleTo(e){const t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;const n=this.dot(e)/t;return Math.acos(vt(n,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const t=this.x-e.x,n=this.y-e.y,r=this.z-e.z;return t*t+n*n+r*r}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)+Math.abs(this.z-e.z)}setFromSpherical(e){return this.setFromSphericalCoords(e.radius,e.phi,e.theta)}setFromSphericalCoords(e,t,n){const r=Math.sin(t)*e;return this.x=r*Math.sin(n),this.y=Math.cos(t)*e,this.z=r*Math.cos(n),this}setFromCylindrical(e){return this.setFromCylindricalCoords(e.radius,e.theta,e.y)}setFromCylindricalCoords(e,t,n){return this.x=e*Math.sin(t),this.y=n,this.z=e*Math.cos(t),this}setFromMatrixPosition(e){const t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this}setFromMatrixScale(e){const t=this.setFromMatrixColumn(e,0).length(),n=this.setFromMatrixColumn(e,1).length(),r=this.setFromMatrixColumn(e,2).length();return this.x=t,this.y=n,this.z=r,this}setFromMatrixColumn(e,t){return this.fromArray(e.elements,t*4)}setFromMatrix3Column(e,t){return this.fromArray(e.elements,t*3)}setFromEuler(e){return this.x=e._x,this.y=e._y,this.z=e._z,this}setFromColor(e){return this.x=e.r,this.y=e.g,this.z=e.b,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){const e=Math.random()*Math.PI*2,t=Math.random()*2-1,n=Math.sqrt(1-t*t);return this.x=n*Math.cos(e),this.y=t,this.z=n*Math.sin(e),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}}const Ui=new F,Ts=new Un;class In{constructor(e=new F(1/0,1/0,1/0),t=new F(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=e,this.max=t}set(e,t){return this.min.copy(e),this.max.copy(t),this}setFromArray(e){this.makeEmpty();for(let t=0,n=e.length;t<n;t+=3)this.expandByPoint(Dt.fromArray(e,t));return this}setFromBufferAttribute(e){this.makeEmpty();for(let t=0,n=e.count;t<n;t++)this.expandByPoint(Dt.fromBufferAttribute(e,t));return this}setFromPoints(e){this.makeEmpty();for(let t=0,n=e.length;t<n;t++)this.expandByPoint(e[t]);return this}setFromCenterAndSize(e,t){const n=Dt.copy(t).multiplyScalar(.5);return this.min.copy(e).sub(n),this.max.copy(e).add(n),this}setFromObject(e,t=!1){return this.makeEmpty(),this.expandByObject(e,t)}clone(){return new this.constructor().copy(this)}copy(e){return this.min.copy(e.min),this.max.copy(e.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(e){return this.isEmpty()?e.set(0,0,0):e.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(e){return this.isEmpty()?e.set(0,0,0):e.subVectors(this.max,this.min)}expandByPoint(e){return this.min.min(e),this.max.max(e),this}expandByVector(e){return this.min.sub(e),this.max.add(e),this}expandByScalar(e){return this.min.addScalar(-e),this.max.addScalar(e),this}expandByObject(e,t=!1){e.updateWorldMatrix(!1,!1);const n=e.geometry;if(n!==void 0){const s=n.getAttribute("position");if(t===!0&&s!==void 0&&e.isInstancedMesh!==!0)for(let o=0,a=s.count;o<a;o++)e.isMesh===!0?e.getVertexPosition(o,Dt):Dt.fromBufferAttribute(s,o),Dt.applyMatrix4(e.matrixWorld),this.expandByPoint(Dt);else e.boundingBox!==void 0?(e.boundingBox===null&&e.computeBoundingBox(),Hn.copy(e.boundingBox)):(n.boundingBox===null&&n.computeBoundingBox(),Hn.copy(n.boundingBox)),Hn.applyMatrix4(e.matrixWorld),this.union(Hn)}const r=e.children;for(let s=0,o=r.length;s<o;s++)this.expandByObject(r[s],t);return this}containsPoint(e){return e.x>=this.min.x&&e.x<=this.max.x&&e.y>=this.min.y&&e.y<=this.max.y&&e.z>=this.min.z&&e.z<=this.max.z}containsBox(e){return this.min.x<=e.min.x&&e.max.x<=this.max.x&&this.min.y<=e.min.y&&e.max.y<=this.max.y&&this.min.z<=e.min.z&&e.max.z<=this.max.z}getParameter(e,t){return t.set((e.x-this.min.x)/(this.max.x-this.min.x),(e.y-this.min.y)/(this.max.y-this.min.y),(e.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(e){return e.max.x>=this.min.x&&e.min.x<=this.max.x&&e.max.y>=this.min.y&&e.min.y<=this.max.y&&e.max.z>=this.min.z&&e.min.z<=this.max.z}intersectsSphere(e){return this.clampPoint(e.center,Dt),Dt.distanceToSquared(e.center)<=e.radius*e.radius}intersectsPlane(e){let t,n;return e.normal.x>0?(t=e.normal.x*this.min.x,n=e.normal.x*this.max.x):(t=e.normal.x*this.max.x,n=e.normal.x*this.min.x),e.normal.y>0?(t+=e.normal.y*this.min.y,n+=e.normal.y*this.max.y):(t+=e.normal.y*this.max.y,n+=e.normal.y*this.min.y),e.normal.z>0?(t+=e.normal.z*this.min.z,n+=e.normal.z*this.max.z):(t+=e.normal.z*this.max.z,n+=e.normal.z*this.min.z),t<=-e.constant&&n>=-e.constant}intersectsTriangle(e){if(this.isEmpty())return!1;this.getCenter(En),Gn.subVectors(this.max,En),W0.subVectors(e.a,En),X0.subVectors(e.b,En),q0.subVectors(e.c,En),h0.subVectors(X0,W0),d0.subVectors(q0,X0),b0.subVectors(W0,q0);let t=[0,-h0.z,h0.y,0,-d0.z,d0.y,0,-b0.z,b0.y,h0.z,0,-h0.x,d0.z,0,-d0.x,b0.z,0,-b0.x,-h0.y,h0.x,0,-d0.y,d0.x,0,-b0.y,b0.x,0];return!Ii(t,W0,X0,q0,Gn)||(t=[1,0,0,0,1,0,0,0,1],!Ii(t,W0,X0,q0,Gn))?!1:(Vn.crossVectors(h0,d0),t=[Vn.x,Vn.y,Vn.z],Ii(t,W0,X0,q0,Gn))}clampPoint(e,t){return t.copy(e).clamp(this.min,this.max)}distanceToPoint(e){return this.clampPoint(e,Dt).distanceTo(e)}getBoundingSphere(e){return this.isEmpty()?e.makeEmpty():(this.getCenter(e.center),e.radius=this.getSize(Dt).length()*.5),e}intersect(e){return this.min.max(e.min),this.max.min(e.max),this.isEmpty()&&this.makeEmpty(),this}union(e){return this.min.min(e.min),this.max.max(e.max),this}applyMatrix4(e){return this.isEmpty()?this:(Yt[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(e),Yt[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(e),Yt[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(e),Yt[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(e),Yt[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(e),Yt[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(e),Yt[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(e),Yt[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(e),this.setFromPoints(Yt),this)}translate(e){return this.min.add(e),this.max.add(e),this}equals(e){return e.min.equals(this.min)&&e.max.equals(this.max)}}const Yt=[new F,new F,new F,new F,new F,new F,new F,new F],Dt=new F,Hn=new In,W0=new F,X0=new F,q0=new F,h0=new F,d0=new F,b0=new F,En=new F,Gn=new F,Vn=new F,T0=new F;function Ii(i,e,t,n,r){for(let s=0,o=i.length-3;s<=o;s+=3){T0.fromArray(i,s);const a=r.x*Math.abs(T0.x)+r.y*Math.abs(T0.y)+r.z*Math.abs(T0.z),l=e.dot(T0),u=t.dot(T0),h=n.dot(T0);if(Math.max(-Math.max(l,u,h),Math.min(l,u,h))>a)return!1}return!0}const ol=new In,yn=new F,Ni=new F;class Si{constructor(e=new F,t=-1){this.isSphere=!0,this.center=e,this.radius=t}set(e,t){return this.center.copy(e),this.radius=t,this}setFromPoints(e,t){const n=this.center;t!==void 0?n.copy(t):ol.setFromPoints(e).getCenter(n);let r=0;for(let s=0,o=e.length;s<o;s++)r=Math.max(r,n.distanceToSquared(e[s]));return this.radius=Math.sqrt(r),this}copy(e){return this.center.copy(e.center),this.radius=e.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(e){return e.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(e){return e.distanceTo(this.center)-this.radius}intersectsSphere(e){const t=this.radius+e.radius;return e.center.distanceToSquared(this.center)<=t*t}intersectsBox(e){return e.intersectsSphere(this)}intersectsPlane(e){return Math.abs(e.distanceToPoint(this.center))<=this.radius}clampPoint(e,t){const n=this.center.distanceToSquared(e);return t.copy(e),n>this.radius*this.radius&&(t.sub(this.center).normalize(),t.multiplyScalar(this.radius).add(this.center)),t}getBoundingBox(e){return this.isEmpty()?(e.makeEmpty(),e):(e.set(this.center,this.center),e.expandByScalar(this.radius),e)}applyMatrix4(e){return this.center.applyMatrix4(e),this.radius=this.radius*e.getMaxScaleOnAxis(),this}translate(e){return this.center.add(e),this}expandByPoint(e){if(this.isEmpty())return this.center.copy(e),this.radius=0,this;yn.subVectors(e,this.center);const t=yn.lengthSq();if(t>this.radius*this.radius){const n=Math.sqrt(t),r=(n-this.radius)*.5;this.center.addScaledVector(yn,r/n),this.radius+=r}return this}union(e){return e.isEmpty()?this:this.isEmpty()?(this.copy(e),this):(this.center.equals(e.center)===!0?this.radius=Math.max(this.radius,e.radius):(Ni.subVectors(e.center,this.center).setLength(e.radius),this.expandByPoint(yn.copy(e.center).add(Ni)),this.expandByPoint(yn.copy(e.center).sub(Ni))),this)}equals(e){return e.center.equals(this.center)&&e.radius===this.radius}clone(){return new this.constructor().copy(this)}}const $t=new F,Fi=new F,kn=new F,f0=new F,Oi=new F,Wn=new F,Bi=new F;class Ua{constructor(e=new F,t=new F(0,0,-1)){this.origin=e,this.direction=t}set(e,t){return this.origin.copy(e),this.direction.copy(t),this}copy(e){return this.origin.copy(e.origin),this.direction.copy(e.direction),this}at(e,t){return t.copy(this.origin).addScaledVector(this.direction,e)}lookAt(e){return this.direction.copy(e).sub(this.origin).normalize(),this}recast(e){return this.origin.copy(this.at(e,$t)),this}closestPointToPoint(e,t){t.subVectors(e,this.origin);const n=t.dot(this.direction);return n<0?t.copy(this.origin):t.copy(this.origin).addScaledVector(this.direction,n)}distanceToPoint(e){return Math.sqrt(this.distanceSqToPoint(e))}distanceSqToPoint(e){const t=$t.subVectors(e,this.origin).dot(this.direction);return t<0?this.origin.distanceToSquared(e):($t.copy(this.origin).addScaledVector(this.direction,t),$t.distanceToSquared(e))}distanceSqToSegment(e,t,n,r){Fi.copy(e).add(t).multiplyScalar(.5),kn.copy(t).sub(e).normalize(),f0.copy(this.origin).sub(Fi);const s=e.distanceTo(t)*.5,o=-this.direction.dot(kn),a=f0.dot(this.direction),l=-f0.dot(kn),u=f0.lengthSq(),h=Math.abs(1-o*o);let f,d,m,g;if(h>0)if(f=o*l-a,d=o*a-l,g=s*h,f>=0)if(d>=-g)if(d<=g){const M=1/h;f*=M,d*=M,m=f*(f+o*d+2*a)+d*(o*f+d+2*l)+u}else d=s,f=Math.max(0,-(o*d+a)),m=-f*f+d*(d+2*l)+u;else d=-s,f=Math.max(0,-(o*d+a)),m=-f*f+d*(d+2*l)+u;else d<=-g?(f=Math.max(0,-(-o*s+a)),d=f>0?-s:Math.min(Math.max(-s,-l),s),m=-f*f+d*(d+2*l)+u):d<=g?(f=0,d=Math.min(Math.max(-s,-l),s),m=d*(d+2*l)+u):(f=Math.max(0,-(o*s+a)),d=f>0?s:Math.min(Math.max(-s,-l),s),m=-f*f+d*(d+2*l)+u);else d=o>0?-s:s,f=Math.max(0,-(o*d+a)),m=-f*f+d*(d+2*l)+u;return n&&n.copy(this.origin).addScaledVector(this.direction,f),r&&r.copy(Fi).addScaledVector(kn,d),m}intersectSphere(e,t){$t.subVectors(e.center,this.origin);const n=$t.dot(this.direction),r=$t.dot($t)-n*n,s=e.radius*e.radius;if(r>s)return null;const o=Math.sqrt(s-r),a=n-o,l=n+o;return l<0?null:a<0?this.at(l,t):this.at(a,t)}intersectsSphere(e){return this.distanceSqToPoint(e.center)<=e.radius*e.radius}distanceToPlane(e){const t=e.normal.dot(this.direction);if(t===0)return e.distanceToPoint(this.origin)===0?0:null;const n=-(this.origin.dot(e.normal)+e.constant)/t;return n>=0?n:null}intersectPlane(e,t){const n=this.distanceToPlane(e);return n===null?null:this.at(n,t)}intersectsPlane(e){const t=e.distanceToPoint(this.origin);return t===0||e.normal.dot(this.direction)*t<0}intersectBox(e,t){let n,r,s,o,a,l;const u=1/this.direction.x,h=1/this.direction.y,f=1/this.direction.z,d=this.origin;return u>=0?(n=(e.min.x-d.x)*u,r=(e.max.x-d.x)*u):(n=(e.max.x-d.x)*u,r=(e.min.x-d.x)*u),h>=0?(s=(e.min.y-d.y)*h,o=(e.max.y-d.y)*h):(s=(e.max.y-d.y)*h,o=(e.min.y-d.y)*h),n>o||s>r||((s>n||isNaN(n))&&(n=s),(o<r||isNaN(r))&&(r=o),f>=0?(a=(e.min.z-d.z)*f,l=(e.max.z-d.z)*f):(a=(e.max.z-d.z)*f,l=(e.min.z-d.z)*f),n>l||a>r)||((a>n||n!==n)&&(n=a),(l<r||r!==r)&&(r=l),r<0)?null:this.at(n>=0?n:r,t)}intersectsBox(e){return this.intersectBox(e,$t)!==null}intersectTriangle(e,t,n,r,s){Oi.subVectors(t,e),Wn.subVectors(n,e),Bi.crossVectors(Oi,Wn);let o=this.direction.dot(Bi),a;if(o>0){if(r)return null;a=1}else if(o<0)a=-1,o=-o;else return null;f0.subVectors(this.origin,e);const l=a*this.direction.dot(Wn.crossVectors(f0,Wn));if(l<0)return null;const u=a*this.direction.dot(Oi.cross(f0));if(u<0||l+u>o)return null;const h=-a*f0.dot(Bi);return h<0?null:this.at(h/o,s)}applyMatrix4(e){return this.origin.applyMatrix4(e),this.direction.transformDirection(e),this}equals(e){return e.origin.equals(this.origin)&&e.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}}class st{constructor(e,t,n,r,s,o,a,l,u,h,f,d,m,g,M,p){st.prototype.isMatrix4=!0,this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],e!==void 0&&this.set(e,t,n,r,s,o,a,l,u,h,f,d,m,g,M,p)}set(e,t,n,r,s,o,a,l,u,h,f,d,m,g,M,p){const c=this.elements;return c[0]=e,c[4]=t,c[8]=n,c[12]=r,c[1]=s,c[5]=o,c[9]=a,c[13]=l,c[2]=u,c[6]=h,c[10]=f,c[14]=d,c[3]=m,c[7]=g,c[11]=M,c[15]=p,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new st().fromArray(this.elements)}copy(e){const t=this.elements,n=e.elements;return t[0]=n[0],t[1]=n[1],t[2]=n[2],t[3]=n[3],t[4]=n[4],t[5]=n[5],t[6]=n[6],t[7]=n[7],t[8]=n[8],t[9]=n[9],t[10]=n[10],t[11]=n[11],t[12]=n[12],t[13]=n[13],t[14]=n[14],t[15]=n[15],this}copyPosition(e){const t=this.elements,n=e.elements;return t[12]=n[12],t[13]=n[13],t[14]=n[14],this}setFromMatrix3(e){const t=e.elements;return this.set(t[0],t[3],t[6],0,t[1],t[4],t[7],0,t[2],t[5],t[8],0,0,0,0,1),this}extractBasis(e,t,n){return e.setFromMatrixColumn(this,0),t.setFromMatrixColumn(this,1),n.setFromMatrixColumn(this,2),this}makeBasis(e,t,n){return this.set(e.x,t.x,n.x,0,e.y,t.y,n.y,0,e.z,t.z,n.z,0,0,0,0,1),this}extractRotation(e){const t=this.elements,n=e.elements,r=1/Y0.setFromMatrixColumn(e,0).length(),s=1/Y0.setFromMatrixColumn(e,1).length(),o=1/Y0.setFromMatrixColumn(e,2).length();return t[0]=n[0]*r,t[1]=n[1]*r,t[2]=n[2]*r,t[3]=0,t[4]=n[4]*s,t[5]=n[5]*s,t[6]=n[6]*s,t[7]=0,t[8]=n[8]*o,t[9]=n[9]*o,t[10]=n[10]*o,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromEuler(e){const t=this.elements,n=e.x,r=e.y,s=e.z,o=Math.cos(n),a=Math.sin(n),l=Math.cos(r),u=Math.sin(r),h=Math.cos(s),f=Math.sin(s);if(e.order==="XYZ"){const d=o*h,m=o*f,g=a*h,M=a*f;t[0]=l*h,t[4]=-l*f,t[8]=u,t[1]=m+g*u,t[5]=d-M*u,t[9]=-a*l,t[2]=M-d*u,t[6]=g+m*u,t[10]=o*l}else if(e.order==="YXZ"){const d=l*h,m=l*f,g=u*h,M=u*f;t[0]=d+M*a,t[4]=g*a-m,t[8]=o*u,t[1]=o*f,t[5]=o*h,t[9]=-a,t[2]=m*a-g,t[6]=M+d*a,t[10]=o*l}else if(e.order==="ZXY"){const d=l*h,m=l*f,g=u*h,M=u*f;t[0]=d-M*a,t[4]=-o*f,t[8]=g+m*a,t[1]=m+g*a,t[5]=o*h,t[9]=M-d*a,t[2]=-o*u,t[6]=a,t[10]=o*l}else if(e.order==="ZYX"){const d=o*h,m=o*f,g=a*h,M=a*f;t[0]=l*h,t[4]=g*u-m,t[8]=d*u+M,t[1]=l*f,t[5]=M*u+d,t[9]=m*u-g,t[2]=-u,t[6]=a*l,t[10]=o*l}else if(e.order==="YZX"){const d=o*l,m=o*u,g=a*l,M=a*u;t[0]=l*h,t[4]=M-d*f,t[8]=g*f+m,t[1]=f,t[5]=o*h,t[9]=-a*h,t[2]=-u*h,t[6]=m*f+g,t[10]=d-M*f}else if(e.order==="XZY"){const d=o*l,m=o*u,g=a*l,M=a*u;t[0]=l*h,t[4]=-f,t[8]=u*h,t[1]=d*f+M,t[5]=o*h,t[9]=m*f-g,t[2]=g*f-m,t[6]=a*h,t[10]=M*f+d}return t[3]=0,t[7]=0,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromQuaternion(e){return this.compose(ll,e,cl)}lookAt(e,t,n){const r=this.elements;return yt.subVectors(e,t),yt.lengthSq()===0&&(yt.z=1),yt.normalize(),p0.crossVectors(n,yt),p0.lengthSq()===0&&(Math.abs(n.z)===1?yt.x+=1e-4:yt.z+=1e-4,yt.normalize(),p0.crossVectors(n,yt)),p0.normalize(),Xn.crossVectors(yt,p0),r[0]=p0.x,r[4]=Xn.x,r[8]=yt.x,r[1]=p0.y,r[5]=Xn.y,r[9]=yt.y,r[2]=p0.z,r[6]=Xn.z,r[10]=yt.z,this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){const n=e.elements,r=t.elements,s=this.elements,o=n[0],a=n[4],l=n[8],u=n[12],h=n[1],f=n[5],d=n[9],m=n[13],g=n[2],M=n[6],p=n[10],c=n[14],b=n[3],y=n[7],E=n[11],I=n[15],R=r[0],A=r[4],C=r[8],x=r[12],v=r[1],w=r[5],H=r[9],B=r[13],X=r[2],K=r[6],k=r[10],j=r[14],V=r[3],re=r[7],ue=r[11],Me=r[15];return s[0]=o*R+a*v+l*X+u*V,s[4]=o*A+a*w+l*K+u*re,s[8]=o*C+a*H+l*k+u*ue,s[12]=o*x+a*B+l*j+u*Me,s[1]=h*R+f*v+d*X+m*V,s[5]=h*A+f*w+d*K+m*re,s[9]=h*C+f*H+d*k+m*ue,s[13]=h*x+f*B+d*j+m*Me,s[2]=g*R+M*v+p*X+c*V,s[6]=g*A+M*w+p*K+c*re,s[10]=g*C+M*H+p*k+c*ue,s[14]=g*x+M*B+p*j+c*Me,s[3]=b*R+y*v+E*X+I*V,s[7]=b*A+y*w+E*K+I*re,s[11]=b*C+y*H+E*k+I*ue,s[15]=b*x+y*B+E*j+I*Me,this}multiplyScalar(e){const t=this.elements;return t[0]*=e,t[4]*=e,t[8]*=e,t[12]*=e,t[1]*=e,t[5]*=e,t[9]*=e,t[13]*=e,t[2]*=e,t[6]*=e,t[10]*=e,t[14]*=e,t[3]*=e,t[7]*=e,t[11]*=e,t[15]*=e,this}determinant(){const e=this.elements,t=e[0],n=e[4],r=e[8],s=e[12],o=e[1],a=e[5],l=e[9],u=e[13],h=e[2],f=e[6],d=e[10],m=e[14],g=e[3],M=e[7],p=e[11],c=e[15];return g*(+s*l*f-r*u*f-s*a*d+n*u*d+r*a*m-n*l*m)+M*(+t*l*m-t*u*d+s*o*d-r*o*m+r*u*h-s*l*h)+p*(+t*u*f-t*a*m-s*o*f+n*o*m+s*a*h-n*u*h)+c*(-r*a*h-t*l*f+t*a*d+r*o*f-n*o*d+n*l*h)}transpose(){const e=this.elements;let t;return t=e[1],e[1]=e[4],e[4]=t,t=e[2],e[2]=e[8],e[8]=t,t=e[6],e[6]=e[9],e[9]=t,t=e[3],e[3]=e[12],e[12]=t,t=e[7],e[7]=e[13],e[13]=t,t=e[11],e[11]=e[14],e[14]=t,this}setPosition(e,t,n){const r=this.elements;return e.isVector3?(r[12]=e.x,r[13]=e.y,r[14]=e.z):(r[12]=e,r[13]=t,r[14]=n),this}invert(){const e=this.elements,t=e[0],n=e[1],r=e[2],s=e[3],o=e[4],a=e[5],l=e[6],u=e[7],h=e[8],f=e[9],d=e[10],m=e[11],g=e[12],M=e[13],p=e[14],c=e[15],b=f*p*u-M*d*u+M*l*m-a*p*m-f*l*c+a*d*c,y=g*d*u-h*p*u-g*l*m+o*p*m+h*l*c-o*d*c,E=h*M*u-g*f*u+g*a*m-o*M*m-h*a*c+o*f*c,I=g*f*l-h*M*l-g*a*d+o*M*d+h*a*p-o*f*p,R=t*b+n*y+r*E+s*I;if(R===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);const A=1/R;return e[0]=b*A,e[1]=(M*d*s-f*p*s-M*r*m+n*p*m+f*r*c-n*d*c)*A,e[2]=(a*p*s-M*l*s+M*r*u-n*p*u-a*r*c+n*l*c)*A,e[3]=(f*l*s-a*d*s-f*r*u+n*d*u+a*r*m-n*l*m)*A,e[4]=y*A,e[5]=(h*p*s-g*d*s+g*r*m-t*p*m-h*r*c+t*d*c)*A,e[6]=(g*l*s-o*p*s-g*r*u+t*p*u+o*r*c-t*l*c)*A,e[7]=(o*d*s-h*l*s+h*r*u-t*d*u-o*r*m+t*l*m)*A,e[8]=E*A,e[9]=(g*f*s-h*M*s-g*n*m+t*M*m+h*n*c-t*f*c)*A,e[10]=(o*M*s-g*a*s+g*n*u-t*M*u-o*n*c+t*a*c)*A,e[11]=(h*a*s-o*f*s-h*n*u+t*f*u+o*n*m-t*a*m)*A,e[12]=I*A,e[13]=(h*M*r-g*f*r+g*n*d-t*M*d-h*n*p+t*f*p)*A,e[14]=(g*a*r-o*M*r-g*n*l+t*M*l+o*n*p-t*a*p)*A,e[15]=(o*f*r-h*a*r+h*n*l-t*f*l-o*n*d+t*a*d)*A,this}scale(e){const t=this.elements,n=e.x,r=e.y,s=e.z;return t[0]*=n,t[4]*=r,t[8]*=s,t[1]*=n,t[5]*=r,t[9]*=s,t[2]*=n,t[6]*=r,t[10]*=s,t[3]*=n,t[7]*=r,t[11]*=s,this}getMaxScaleOnAxis(){const e=this.elements,t=e[0]*e[0]+e[1]*e[1]+e[2]*e[2],n=e[4]*e[4]+e[5]*e[5]+e[6]*e[6],r=e[8]*e[8]+e[9]*e[9]+e[10]*e[10];return Math.sqrt(Math.max(t,n,r))}makeTranslation(e,t,n){return e.isVector3?this.set(1,0,0,e.x,0,1,0,e.y,0,0,1,e.z,0,0,0,1):this.set(1,0,0,e,0,1,0,t,0,0,1,n,0,0,0,1),this}makeRotationX(e){const t=Math.cos(e),n=Math.sin(e);return this.set(1,0,0,0,0,t,-n,0,0,n,t,0,0,0,0,1),this}makeRotationY(e){const t=Math.cos(e),n=Math.sin(e);return this.set(t,0,n,0,0,1,0,0,-n,0,t,0,0,0,0,1),this}makeRotationZ(e){const t=Math.cos(e),n=Math.sin(e);return this.set(t,-n,0,0,n,t,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(e,t){const n=Math.cos(t),r=Math.sin(t),s=1-n,o=e.x,a=e.y,l=e.z,u=s*o,h=s*a;return this.set(u*o+n,u*a-r*l,u*l+r*a,0,u*a+r*l,h*a+n,h*l-r*o,0,u*l-r*a,h*l+r*o,s*l*l+n,0,0,0,0,1),this}makeScale(e,t,n){return this.set(e,0,0,0,0,t,0,0,0,0,n,0,0,0,0,1),this}makeShear(e,t,n,r,s,o){return this.set(1,n,s,0,e,1,o,0,t,r,1,0,0,0,0,1),this}compose(e,t,n){const r=this.elements,s=t._x,o=t._y,a=t._z,l=t._w,u=s+s,h=o+o,f=a+a,d=s*u,m=s*h,g=s*f,M=o*h,p=o*f,c=a*f,b=l*u,y=l*h,E=l*f,I=n.x,R=n.y,A=n.z;return r[0]=(1-(M+c))*I,r[1]=(m+E)*I,r[2]=(g-y)*I,r[3]=0,r[4]=(m-E)*R,r[5]=(1-(d+c))*R,r[6]=(p+b)*R,r[7]=0,r[8]=(g+y)*A,r[9]=(p-b)*A,r[10]=(1-(d+M))*A,r[11]=0,r[12]=e.x,r[13]=e.y,r[14]=e.z,r[15]=1,this}decompose(e,t,n){const r=this.elements;let s=Y0.set(r[0],r[1],r[2]).length();const o=Y0.set(r[4],r[5],r[6]).length(),a=Y0.set(r[8],r[9],r[10]).length();this.determinant()<0&&(s=-s),e.x=r[12],e.y=r[13],e.z=r[14],Ut.copy(this);const u=1/s,h=1/o,f=1/a;return Ut.elements[0]*=u,Ut.elements[1]*=u,Ut.elements[2]*=u,Ut.elements[4]*=h,Ut.elements[5]*=h,Ut.elements[6]*=h,Ut.elements[8]*=f,Ut.elements[9]*=f,Ut.elements[10]*=f,t.setFromRotationMatrix(Ut),n.x=s,n.y=o,n.z=a,this}makePerspective(e,t,n,r,s,o,a=i0){const l=this.elements,u=2*s/(t-e),h=2*s/(n-r),f=(t+e)/(t-e),d=(n+r)/(n-r);let m,g;if(a===i0)m=-(o+s)/(o-s),g=-2*o*s/(o-s);else if(a===mi)m=-o/(o-s),g=-o*s/(o-s);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+a);return l[0]=u,l[4]=0,l[8]=f,l[12]=0,l[1]=0,l[5]=h,l[9]=d,l[13]=0,l[2]=0,l[6]=0,l[10]=m,l[14]=g,l[3]=0,l[7]=0,l[11]=-1,l[15]=0,this}makeOrthographic(e,t,n,r,s,o,a=i0){const l=this.elements,u=1/(t-e),h=1/(n-r),f=1/(o-s),d=(t+e)*u,m=(n+r)*h;let g,M;if(a===i0)g=(o+s)*f,M=-2*f;else if(a===mi)g=s*f,M=-1*f;else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+a);return l[0]=2*u,l[4]=0,l[8]=0,l[12]=-d,l[1]=0,l[5]=2*h,l[9]=0,l[13]=-m,l[2]=0,l[6]=0,l[10]=M,l[14]=-g,l[3]=0,l[7]=0,l[11]=0,l[15]=1,this}equals(e){const t=this.elements,n=e.elements;for(let r=0;r<16;r++)if(t[r]!==n[r])return!1;return!0}fromArray(e,t=0){for(let n=0;n<16;n++)this.elements[n]=e[n+t];return this}toArray(e=[],t=0){const n=this.elements;return e[t]=n[0],e[t+1]=n[1],e[t+2]=n[2],e[t+3]=n[3],e[t+4]=n[4],e[t+5]=n[5],e[t+6]=n[6],e[t+7]=n[7],e[t+8]=n[8],e[t+9]=n[9],e[t+10]=n[10],e[t+11]=n[11],e[t+12]=n[12],e[t+13]=n[13],e[t+14]=n[14],e[t+15]=n[15],e}}const Y0=new F,Ut=new st,ll=new F(0,0,0),cl=new F(1,1,1),p0=new F,Xn=new F,yt=new F,As=new st,ws=new Un;class l0{constructor(e=0,t=0,n=0,r=l0.DEFAULT_ORDER){this.isEuler=!0,this._x=e,this._y=t,this._z=n,this._order=r}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get order(){return this._order}set order(e){this._order=e,this._onChangeCallback()}set(e,t,n,r=this._order){return this._x=e,this._y=t,this._z=n,this._order=r,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(e){return this._x=e._x,this._y=e._y,this._z=e._z,this._order=e._order,this._onChangeCallback(),this}setFromRotationMatrix(e,t=this._order,n=!0){const r=e.elements,s=r[0],o=r[4],a=r[8],l=r[1],u=r[5],h=r[9],f=r[2],d=r[6],m=r[10];switch(t){case"XYZ":this._y=Math.asin(vt(a,-1,1)),Math.abs(a)<.9999999?(this._x=Math.atan2(-h,m),this._z=Math.atan2(-o,s)):(this._x=Math.atan2(d,u),this._z=0);break;case"YXZ":this._x=Math.asin(-vt(h,-1,1)),Math.abs(h)<.9999999?(this._y=Math.atan2(a,m),this._z=Math.atan2(l,u)):(this._y=Math.atan2(-f,s),this._z=0);break;case"ZXY":this._x=Math.asin(vt(d,-1,1)),Math.abs(d)<.9999999?(this._y=Math.atan2(-f,m),this._z=Math.atan2(-o,u)):(this._y=0,this._z=Math.atan2(l,s));break;case"ZYX":this._y=Math.asin(-vt(f,-1,1)),Math.abs(f)<.9999999?(this._x=Math.atan2(d,m),this._z=Math.atan2(l,s)):(this._x=0,this._z=Math.atan2(-o,u));break;case"YZX":this._z=Math.asin(vt(l,-1,1)),Math.abs(l)<.9999999?(this._x=Math.atan2(-h,u),this._y=Math.atan2(-f,s)):(this._x=0,this._y=Math.atan2(a,m));break;case"XZY":this._z=Math.asin(-vt(o,-1,1)),Math.abs(o)<.9999999?(this._x=Math.atan2(d,u),this._y=Math.atan2(a,s)):(this._x=Math.atan2(-h,m),this._y=0);break;default:console.warn("THREE.Euler: .setFromRotationMatrix() encountered an unknown order: "+t)}return this._order=t,n===!0&&this._onChangeCallback(),this}setFromQuaternion(e,t,n){return As.makeRotationFromQuaternion(e),this.setFromRotationMatrix(As,t,n)}setFromVector3(e,t=this._order){return this.set(e.x,e.y,e.z,t)}reorder(e){return ws.setFromEuler(this),this.setFromQuaternion(ws,e)}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._order===this._order}fromArray(e){return this._x=e[0],this._y=e[1],this._z=e[2],e[3]!==void 0&&(this._order=e[3]),this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._order,e}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}}l0.DEFAULT_ORDER="XYZ";class Ia{constructor(){this.mask=1}set(e){this.mask=(1<<e|0)>>>0}enable(e){this.mask|=1<<e|0}enableAll(){this.mask=-1}toggle(e){this.mask^=1<<e|0}disable(e){this.mask&=~(1<<e|0)}disableAll(){this.mask=0}test(e){return(this.mask&e.mask)!==0}isEnabled(e){return(this.mask&(1<<e|0))!==0}}let ul=0;const Rs=new F,$0=new Un,Kt=new st,qn=new F,bn=new F,hl=new F,dl=new Un,Cs=new F(1,0,0),Ps=new F(0,1,0),Ls=new F(0,0,1),Ds={type:"added"},fl={type:"removed"},K0={type:"childadded",child:null},zi={type:"childremoved",child:null};class St extends gn{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:ul++}),this.uuid=Dn(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=St.DEFAULT_UP.clone();const e=new F,t=new l0,n=new Un,r=new F(1,1,1);function s(){n.setFromEuler(t,!1)}function o(){t.setFromQuaternion(n,void 0,!1)}t._onChange(s),n._onChange(o),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:e},rotation:{configurable:!0,enumerable:!0,value:t},quaternion:{configurable:!0,enumerable:!0,value:n},scale:{configurable:!0,enumerable:!0,value:r},modelViewMatrix:{value:new st},normalMatrix:{value:new Pe}}),this.matrix=new st,this.matrixWorld=new st,this.matrixAutoUpdate=St.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=St.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new Ia,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.userData={}}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(e){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(e),this.matrix.decompose(this.position,this.quaternion,this.scale)}applyQuaternion(e){return this.quaternion.premultiply(e),this}setRotationFromAxisAngle(e,t){this.quaternion.setFromAxisAngle(e,t)}setRotationFromEuler(e){this.quaternion.setFromEuler(e,!0)}setRotationFromMatrix(e){this.quaternion.setFromRotationMatrix(e)}setRotationFromQuaternion(e){this.quaternion.copy(e)}rotateOnAxis(e,t){return $0.setFromAxisAngle(e,t),this.quaternion.multiply($0),this}rotateOnWorldAxis(e,t){return $0.setFromAxisAngle(e,t),this.quaternion.premultiply($0),this}rotateX(e){return this.rotateOnAxis(Cs,e)}rotateY(e){return this.rotateOnAxis(Ps,e)}rotateZ(e){return this.rotateOnAxis(Ls,e)}translateOnAxis(e,t){return Rs.copy(e).applyQuaternion(this.quaternion),this.position.add(Rs.multiplyScalar(t)),this}translateX(e){return this.translateOnAxis(Cs,e)}translateY(e){return this.translateOnAxis(Ps,e)}translateZ(e){return this.translateOnAxis(Ls,e)}localToWorld(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(this.matrixWorld)}worldToLocal(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(Kt.copy(this.matrixWorld).invert())}lookAt(e,t,n){e.isVector3?qn.copy(e):qn.set(e,t,n);const r=this.parent;this.updateWorldMatrix(!0,!1),bn.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?Kt.lookAt(bn,qn,this.up):Kt.lookAt(qn,bn,this.up),this.quaternion.setFromRotationMatrix(Kt),r&&(Kt.extractRotation(r.matrixWorld),$0.setFromRotationMatrix(Kt),this.quaternion.premultiply($0.invert()))}add(e){if(arguments.length>1){for(let t=0;t<arguments.length;t++)this.add(arguments[t]);return this}return e===this?(console.error("THREE.Object3D.add: object can't be added as a child of itself.",e),this):(e&&e.isObject3D?(e.removeFromParent(),e.parent=this,this.children.push(e),e.dispatchEvent(Ds),K0.child=e,this.dispatchEvent(K0),K0.child=null):console.error("THREE.Object3D.add: object not an instance of THREE.Object3D.",e),this)}remove(e){if(arguments.length>1){for(let n=0;n<arguments.length;n++)this.remove(arguments[n]);return this}const t=this.children.indexOf(e);return t!==-1&&(e.parent=null,this.children.splice(t,1),e.dispatchEvent(fl),zi.child=e,this.dispatchEvent(zi),zi.child=null),this}removeFromParent(){const e=this.parent;return e!==null&&e.remove(this),this}clear(){return this.remove(...this.children)}attach(e){return this.updateWorldMatrix(!0,!1),Kt.copy(this.matrixWorld).invert(),e.parent!==null&&(e.parent.updateWorldMatrix(!0,!1),Kt.multiply(e.parent.matrixWorld)),e.applyMatrix4(Kt),e.removeFromParent(),e.parent=this,this.children.push(e),e.updateWorldMatrix(!1,!0),e.dispatchEvent(Ds),K0.child=e,this.dispatchEvent(K0),K0.child=null,this}getObjectById(e){return this.getObjectByProperty("id",e)}getObjectByName(e){return this.getObjectByProperty("name",e)}getObjectByProperty(e,t){if(this[e]===t)return this;for(let n=0,r=this.children.length;n<r;n++){const o=this.children[n].getObjectByProperty(e,t);if(o!==void 0)return o}}getObjectsByProperty(e,t,n=[]){this[e]===t&&n.push(this);const r=this.children;for(let s=0,o=r.length;s<o;s++)r[s].getObjectsByProperty(e,t,n);return n}getWorldPosition(e){return this.updateWorldMatrix(!0,!1),e.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(bn,e,hl),e}getWorldScale(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(bn,dl,e),e}getWorldDirection(e){this.updateWorldMatrix(!0,!1);const t=this.matrixWorld.elements;return e.set(t[8],t[9],t[10]).normalize()}raycast(){}traverse(e){e(this);const t=this.children;for(let n=0,r=t.length;n<r;n++)t[n].traverse(e)}traverseVisible(e){if(this.visible===!1)return;e(this);const t=this.children;for(let n=0,r=t.length;n<r;n++)t[n].traverseVisible(e)}traverseAncestors(e){const t=this.parent;t!==null&&(e(t),t.traverseAncestors(e))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale),this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(e){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||e)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,e=!0);const t=this.children;for(let n=0,r=t.length;n<r;n++)t[n].updateMatrixWorld(e)}updateWorldMatrix(e,t){const n=this.parent;if(e===!0&&n!==null&&n.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),t===!0){const r=this.children;for(let s=0,o=r.length;s<o;s++)r[s].updateWorldMatrix(!1,!0)}}toJSON(e){const t=e===void 0||typeof e=="string",n={};t&&(e={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},n.metadata={version:4.6,type:"Object",generator:"Object3D.toJSON"});const r={};r.uuid=this.uuid,r.type=this.type,this.name!==""&&(r.name=this.name),this.castShadow===!0&&(r.castShadow=!0),this.receiveShadow===!0&&(r.receiveShadow=!0),this.visible===!1&&(r.visible=!1),this.frustumCulled===!1&&(r.frustumCulled=!1),this.renderOrder!==0&&(r.renderOrder=this.renderOrder),Object.keys(this.userData).length>0&&(r.userData=this.userData),r.layers=this.layers.mask,r.matrix=this.matrix.toArray(),r.up=this.up.toArray(),this.matrixAutoUpdate===!1&&(r.matrixAutoUpdate=!1),this.isInstancedMesh&&(r.type="InstancedMesh",r.count=this.count,r.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(r.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(r.type="BatchedMesh",r.perObjectFrustumCulled=this.perObjectFrustumCulled,r.sortObjects=this.sortObjects,r.drawRanges=this._drawRanges,r.reservedRanges=this._reservedRanges,r.visibility=this._visibility,r.active=this._active,r.bounds=this._bounds.map(a=>({boxInitialized:a.boxInitialized,boxMin:a.box.min.toArray(),boxMax:a.box.max.toArray(),sphereInitialized:a.sphereInitialized,sphereRadius:a.sphere.radius,sphereCenter:a.sphere.center.toArray()})),r.maxInstanceCount=this._maxInstanceCount,r.maxVertexCount=this._maxVertexCount,r.maxIndexCount=this._maxIndexCount,r.geometryInitialized=this._geometryInitialized,r.geometryCount=this._geometryCount,r.matricesTexture=this._matricesTexture.toJSON(e),this._colorsTexture!==null&&(r.colorsTexture=this._colorsTexture.toJSON(e)),this.boundingSphere!==null&&(r.boundingSphere={center:r.boundingSphere.center.toArray(),radius:r.boundingSphere.radius}),this.boundingBox!==null&&(r.boundingBox={min:r.boundingBox.min.toArray(),max:r.boundingBox.max.toArray()}));function s(a,l){return a[l.uuid]===void 0&&(a[l.uuid]=l.toJSON(e)),l.uuid}if(this.isScene)this.background&&(this.background.isColor?r.background=this.background.toJSON():this.background.isTexture&&(r.background=this.background.toJSON(e).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(r.environment=this.environment.toJSON(e).uuid);else if(this.isMesh||this.isLine||this.isPoints){r.geometry=s(e.geometries,this.geometry);const a=this.geometry.parameters;if(a!==void 0&&a.shapes!==void 0){const l=a.shapes;if(Array.isArray(l))for(let u=0,h=l.length;u<h;u++){const f=l[u];s(e.shapes,f)}else s(e.shapes,l)}}if(this.isSkinnedMesh&&(r.bindMode=this.bindMode,r.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(s(e.skeletons,this.skeleton),r.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){const a=[];for(let l=0,u=this.material.length;l<u;l++)a.push(s(e.materials,this.material[l]));r.material=a}else r.material=s(e.materials,this.material);if(this.children.length>0){r.children=[];for(let a=0;a<this.children.length;a++)r.children.push(this.children[a].toJSON(e).object)}if(this.animations.length>0){r.animations=[];for(let a=0;a<this.animations.length;a++){const l=this.animations[a];r.animations.push(s(e.animations,l))}}if(t){const a=o(e.geometries),l=o(e.materials),u=o(e.textures),h=o(e.images),f=o(e.shapes),d=o(e.skeletons),m=o(e.animations),g=o(e.nodes);a.length>0&&(n.geometries=a),l.length>0&&(n.materials=l),u.length>0&&(n.textures=u),h.length>0&&(n.images=h),f.length>0&&(n.shapes=f),d.length>0&&(n.skeletons=d),m.length>0&&(n.animations=m),g.length>0&&(n.nodes=g)}return n.object=r,n;function o(a){const l=[];for(const u in a){const h=a[u];delete h.metadata,l.push(h)}return l}}clone(e){return new this.constructor().copy(this,e)}copy(e,t=!0){if(this.name=e.name,this.up.copy(e.up),this.position.copy(e.position),this.rotation.order=e.rotation.order,this.quaternion.copy(e.quaternion),this.scale.copy(e.scale),this.matrix.copy(e.matrix),this.matrixWorld.copy(e.matrixWorld),this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrixWorldAutoUpdate=e.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=e.matrixWorldNeedsUpdate,this.layers.mask=e.layers.mask,this.visible=e.visible,this.castShadow=e.castShadow,this.receiveShadow=e.receiveShadow,this.frustumCulled=e.frustumCulled,this.renderOrder=e.renderOrder,this.animations=e.animations.slice(),this.userData=JSON.parse(JSON.stringify(e.userData)),t===!0)for(let n=0;n<e.children.length;n++){const r=e.children[n];this.add(r.clone())}return this}}St.DEFAULT_UP=new F(0,1,0);St.DEFAULT_MATRIX_AUTO_UPDATE=!0;St.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;const It=new F,Zt=new F,Hi=new F,jt=new F,Z0=new F,j0=new F,Us=new F,Gi=new F,Vi=new F,ki=new F,Wi=new rt,Xi=new rt,qi=new rt;class Ot{constructor(e=new F,t=new F,n=new F){this.a=e,this.b=t,this.c=n}static getNormal(e,t,n,r){r.subVectors(n,t),It.subVectors(e,t),r.cross(It);const s=r.lengthSq();return s>0?r.multiplyScalar(1/Math.sqrt(s)):r.set(0,0,0)}static getBarycoord(e,t,n,r,s){It.subVectors(r,t),Zt.subVectors(n,t),Hi.subVectors(e,t);const o=It.dot(It),a=It.dot(Zt),l=It.dot(Hi),u=Zt.dot(Zt),h=Zt.dot(Hi),f=o*u-a*a;if(f===0)return s.set(0,0,0),null;const d=1/f,m=(u*l-a*h)*d,g=(o*h-a*l)*d;return s.set(1-m-g,g,m)}static containsPoint(e,t,n,r){return this.getBarycoord(e,t,n,r,jt)===null?!1:jt.x>=0&&jt.y>=0&&jt.x+jt.y<=1}static getInterpolation(e,t,n,r,s,o,a,l){return this.getBarycoord(e,t,n,r,jt)===null?(l.x=0,l.y=0,"z"in l&&(l.z=0),"w"in l&&(l.w=0),null):(l.setScalar(0),l.addScaledVector(s,jt.x),l.addScaledVector(o,jt.y),l.addScaledVector(a,jt.z),l)}static getInterpolatedAttribute(e,t,n,r,s,o){return Wi.setScalar(0),Xi.setScalar(0),qi.setScalar(0),Wi.fromBufferAttribute(e,t),Xi.fromBufferAttribute(e,n),qi.fromBufferAttribute(e,r),o.setScalar(0),o.addScaledVector(Wi,s.x),o.addScaledVector(Xi,s.y),o.addScaledVector(qi,s.z),o}static isFrontFacing(e,t,n,r){return It.subVectors(n,t),Zt.subVectors(e,t),It.cross(Zt).dot(r)<0}set(e,t,n){return this.a.copy(e),this.b.copy(t),this.c.copy(n),this}setFromPointsAndIndices(e,t,n,r){return this.a.copy(e[t]),this.b.copy(e[n]),this.c.copy(e[r]),this}setFromAttributeAndIndices(e,t,n,r){return this.a.fromBufferAttribute(e,t),this.b.fromBufferAttribute(e,n),this.c.fromBufferAttribute(e,r),this}clone(){return new this.constructor().copy(this)}copy(e){return this.a.copy(e.a),this.b.copy(e.b),this.c.copy(e.c),this}getArea(){return It.subVectors(this.c,this.b),Zt.subVectors(this.a,this.b),It.cross(Zt).length()*.5}getMidpoint(e){return e.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(e){return Ot.getNormal(this.a,this.b,this.c,e)}getPlane(e){return e.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(e,t){return Ot.getBarycoord(e,this.a,this.b,this.c,t)}getInterpolation(e,t,n,r,s){return Ot.getInterpolation(e,this.a,this.b,this.c,t,n,r,s)}containsPoint(e){return Ot.containsPoint(e,this.a,this.b,this.c)}isFrontFacing(e){return Ot.isFrontFacing(this.a,this.b,this.c,e)}intersectsBox(e){return e.intersectsTriangle(this)}closestPointToPoint(e,t){const n=this.a,r=this.b,s=this.c;let o,a;Z0.subVectors(r,n),j0.subVectors(s,n),Gi.subVectors(e,n);const l=Z0.dot(Gi),u=j0.dot(Gi);if(l<=0&&u<=0)return t.copy(n);Vi.subVectors(e,r);const h=Z0.dot(Vi),f=j0.dot(Vi);if(h>=0&&f<=h)return t.copy(r);const d=l*f-h*u;if(d<=0&&l>=0&&h<=0)return o=l/(l-h),t.copy(n).addScaledVector(Z0,o);ki.subVectors(e,s);const m=Z0.dot(ki),g=j0.dot(ki);if(g>=0&&m<=g)return t.copy(s);const M=m*u-l*g;if(M<=0&&u>=0&&g<=0)return a=u/(u-g),t.copy(n).addScaledVector(j0,a);const p=h*g-m*f;if(p<=0&&f-h>=0&&m-g>=0)return Us.subVectors(s,r),a=(f-h)/(f-h+(m-g)),t.copy(r).addScaledVector(Us,a);const c=1/(p+M+d);return o=M*c,a=d*c,t.copy(n).addScaledVector(Z0,o).addScaledVector(j0,a)}equals(e){return e.a.equals(this.a)&&e.b.equals(this.b)&&e.c.equals(this.c)}}const Na={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},m0={h:0,s:0,l:0},Yn={h:0,s:0,l:0};function Yi(i,e,t){return t<0&&(t+=1),t>1&&(t-=1),t<1/6?i+(e-i)*6*t:t<1/2?e:t<2/3?i+(e-i)*6*(2/3-t):i}class ke{constructor(e,t,n){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(e,t,n)}set(e,t,n){if(t===void 0&&n===void 0){const r=e;r&&r.isColor?this.copy(r):typeof r=="number"?this.setHex(r):typeof r=="string"&&this.setStyle(r)}else this.setRGB(e,t,n);return this}setScalar(e){return this.r=e,this.g=e,this.b=e,this}setHex(e,t=Ct){return e=Math.floor(e),this.r=(e>>16&255)/255,this.g=(e>>8&255)/255,this.b=(e&255)/255,He.toWorkingColorSpace(this,t),this}setRGB(e,t,n,r=He.workingColorSpace){return this.r=e,this.g=t,this.b=n,He.toWorkingColorSpace(this,r),this}setHSL(e,t,n,r=He.workingColorSpace){if(e=jo(e,1),t=vt(t,0,1),n=vt(n,0,1),t===0)this.r=this.g=this.b=n;else{const s=n<=.5?n*(1+t):n+t-n*t,o=2*n-s;this.r=Yi(o,s,e+1/3),this.g=Yi(o,s,e),this.b=Yi(o,s,e-1/3)}return He.toWorkingColorSpace(this,r),this}setStyle(e,t=Ct){function n(s){s!==void 0&&parseFloat(s)<1&&console.warn("THREE.Color: Alpha component of "+e+" will be ignored.")}let r;if(r=/^(\w+)\(([^\)]*)\)/.exec(e)){let s;const o=r[1],a=r[2];switch(o){case"rgb":case"rgba":if(s=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return n(s[4]),this.setRGB(Math.min(255,parseInt(s[1],10))/255,Math.min(255,parseInt(s[2],10))/255,Math.min(255,parseInt(s[3],10))/255,t);if(s=/^\s*(\d+)\%\s*,\s*(\d+)\%\s*,\s*(\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return n(s[4]),this.setRGB(Math.min(100,parseInt(s[1],10))/100,Math.min(100,parseInt(s[2],10))/100,Math.min(100,parseInt(s[3],10))/100,t);break;case"hsl":case"hsla":if(s=/^\s*(\d*\.?\d+)\s*,\s*(\d*\.?\d+)\%\s*,\s*(\d*\.?\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return n(s[4]),this.setHSL(parseFloat(s[1])/360,parseFloat(s[2])/100,parseFloat(s[3])/100,t);break;default:console.warn("THREE.Color: Unknown color model "+e)}}else if(r=/^\#([A-Fa-f\d]+)$/.exec(e)){const s=r[1],o=s.length;if(o===3)return this.setRGB(parseInt(s.charAt(0),16)/15,parseInt(s.charAt(1),16)/15,parseInt(s.charAt(2),16)/15,t);if(o===6)return this.setHex(parseInt(s,16),t);console.warn("THREE.Color: Invalid hex color "+e)}else if(e&&e.length>0)return this.setColorName(e,t);return this}setColorName(e,t=Ct){const n=Na[e.toLowerCase()];return n!==void 0?this.setHex(n,t):console.warn("THREE.Color: Unknown color "+e),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(e){return this.r=e.r,this.g=e.g,this.b=e.b,this}copySRGBToLinear(e){return this.r=a0(e.r),this.g=a0(e.g),this.b=a0(e.b),this}copyLinearToSRGB(e){return this.r=ln(e.r),this.g=ln(e.g),this.b=ln(e.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(e=Ct){return He.fromWorkingColorSpace(dt.copy(this),e),Math.round(vt(dt.r*255,0,255))*65536+Math.round(vt(dt.g*255,0,255))*256+Math.round(vt(dt.b*255,0,255))}getHexString(e=Ct){return("000000"+this.getHex(e).toString(16)).slice(-6)}getHSL(e,t=He.workingColorSpace){He.fromWorkingColorSpace(dt.copy(this),t);const n=dt.r,r=dt.g,s=dt.b,o=Math.max(n,r,s),a=Math.min(n,r,s);let l,u;const h=(a+o)/2;if(a===o)l=0,u=0;else{const f=o-a;switch(u=h<=.5?f/(o+a):f/(2-o-a),o){case n:l=(r-s)/f+(r<s?6:0);break;case r:l=(s-n)/f+2;break;case s:l=(n-r)/f+4;break}l/=6}return e.h=l,e.s=u,e.l=h,e}getRGB(e,t=He.workingColorSpace){return He.fromWorkingColorSpace(dt.copy(this),t),e.r=dt.r,e.g=dt.g,e.b=dt.b,e}getStyle(e=Ct){He.fromWorkingColorSpace(dt.copy(this),e);const t=dt.r,n=dt.g,r=dt.b;return e!==Ct?`color(${e} ${t.toFixed(3)} ${n.toFixed(3)} ${r.toFixed(3)})`:`rgb(${Math.round(t*255)},${Math.round(n*255)},${Math.round(r*255)})`}offsetHSL(e,t,n){return this.getHSL(m0),this.setHSL(m0.h+e,m0.s+t,m0.l+n)}add(e){return this.r+=e.r,this.g+=e.g,this.b+=e.b,this}addColors(e,t){return this.r=e.r+t.r,this.g=e.g+t.g,this.b=e.b+t.b,this}addScalar(e){return this.r+=e,this.g+=e,this.b+=e,this}sub(e){return this.r=Math.max(0,this.r-e.r),this.g=Math.max(0,this.g-e.g),this.b=Math.max(0,this.b-e.b),this}multiply(e){return this.r*=e.r,this.g*=e.g,this.b*=e.b,this}multiplyScalar(e){return this.r*=e,this.g*=e,this.b*=e,this}lerp(e,t){return this.r+=(e.r-this.r)*t,this.g+=(e.g-this.g)*t,this.b+=(e.b-this.b)*t,this}lerpColors(e,t,n){return this.r=e.r+(t.r-e.r)*n,this.g=e.g+(t.g-e.g)*n,this.b=e.b+(t.b-e.b)*n,this}lerpHSL(e,t){this.getHSL(m0),e.getHSL(Yn);const n=Pi(m0.h,Yn.h,t),r=Pi(m0.s,Yn.s,t),s=Pi(m0.l,Yn.l,t);return this.setHSL(n,r,s),this}setFromVector3(e){return this.r=e.x,this.g=e.y,this.b=e.z,this}applyMatrix3(e){const t=this.r,n=this.g,r=this.b,s=e.elements;return this.r=s[0]*t+s[3]*n+s[6]*r,this.g=s[1]*t+s[4]*n+s[7]*r,this.b=s[2]*t+s[5]*n+s[8]*r,this}equals(e){return e.r===this.r&&e.g===this.g&&e.b===this.b}fromArray(e,t=0){return this.r=e[t],this.g=e[t+1],this.b=e[t+2],this}toArray(e=[],t=0){return e[t]=this.r,e[t+1]=this.g,e[t+2]=this.b,e}fromBufferAttribute(e,t){return this.r=e.getX(t),this.g=e.getY(t),this.b=e.getZ(t),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}}const dt=new ke;ke.NAMES=Na;let pl=0;class Nn extends gn{static get type(){return"Material"}get type(){return this.constructor.type}set type(e){}constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:pl++}),this.uuid=Dn(),this.name="",this.blending=an,this.side=E0,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=sr,this.blendDst=ar,this.blendEquation=I0,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new ke(0,0,0),this.blendAlpha=0,this.depthFunc=cn,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=gs,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=V0,this.stencilZFail=V0,this.stencilZPass=V0,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(e){this._alphaTest>0!=e>0&&this.version++,this._alphaTest=e}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(e){if(e!==void 0)for(const t in e){const n=e[t];if(n===void 0){console.warn(`THREE.Material: parameter '${t}' has value of undefined.`);continue}const r=this[t];if(r===void 0){console.warn(`THREE.Material: '${t}' is not a property of THREE.${this.type}.`);continue}r&&r.isColor?r.set(n):r&&r.isVector3&&n&&n.isVector3?r.copy(n):this[t]=n}}toJSON(e){const t=e===void 0||typeof e=="string";t&&(e={textures:{},images:{}});const n={metadata:{version:4.6,type:"Material",generator:"Material.toJSON"}};n.uuid=this.uuid,n.type=this.type,this.name!==""&&(n.name=this.name),this.color&&this.color.isColor&&(n.color=this.color.getHex()),this.roughness!==void 0&&(n.roughness=this.roughness),this.metalness!==void 0&&(n.metalness=this.metalness),this.sheen!==void 0&&(n.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(n.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(n.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(n.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&this.emissiveIntensity!==1&&(n.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(n.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(n.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(n.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(n.shininess=this.shininess),this.clearcoat!==void 0&&(n.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(n.clearcoatRoughness=this.clearcoatRoughness),this.clearcoatMap&&this.clearcoatMap.isTexture&&(n.clearcoatMap=this.clearcoatMap.toJSON(e).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(n.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(e).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(n.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(e).uuid,n.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.dispersion!==void 0&&(n.dispersion=this.dispersion),this.iridescence!==void 0&&(n.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(n.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessRange!==void 0&&(n.iridescenceThicknessRange=this.iridescenceThicknessRange),this.iridescenceMap&&this.iridescenceMap.isTexture&&(n.iridescenceMap=this.iridescenceMap.toJSON(e).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(n.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(e).uuid),this.anisotropy!==void 0&&(n.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(n.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(n.anisotropyMap=this.anisotropyMap.toJSON(e).uuid),this.map&&this.map.isTexture&&(n.map=this.map.toJSON(e).uuid),this.matcap&&this.matcap.isTexture&&(n.matcap=this.matcap.toJSON(e).uuid),this.alphaMap&&this.alphaMap.isTexture&&(n.alphaMap=this.alphaMap.toJSON(e).uuid),this.lightMap&&this.lightMap.isTexture&&(n.lightMap=this.lightMap.toJSON(e).uuid,n.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(n.aoMap=this.aoMap.toJSON(e).uuid,n.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(n.bumpMap=this.bumpMap.toJSON(e).uuid,n.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(n.normalMap=this.normalMap.toJSON(e).uuid,n.normalMapType=this.normalMapType,n.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(n.displacementMap=this.displacementMap.toJSON(e).uuid,n.displacementScale=this.displacementScale,n.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(n.roughnessMap=this.roughnessMap.toJSON(e).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(n.metalnessMap=this.metalnessMap.toJSON(e).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(n.emissiveMap=this.emissiveMap.toJSON(e).uuid),this.specularMap&&this.specularMap.isTexture&&(n.specularMap=this.specularMap.toJSON(e).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(n.specularIntensityMap=this.specularIntensityMap.toJSON(e).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(n.specularColorMap=this.specularColorMap.toJSON(e).uuid),this.envMap&&this.envMap.isTexture&&(n.envMap=this.envMap.toJSON(e).uuid,this.combine!==void 0&&(n.combine=this.combine)),this.envMapRotation!==void 0&&(n.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(n.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(n.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(n.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(n.gradientMap=this.gradientMap.toJSON(e).uuid),this.transmission!==void 0&&(n.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(n.transmissionMap=this.transmissionMap.toJSON(e).uuid),this.thickness!==void 0&&(n.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(n.thicknessMap=this.thicknessMap.toJSON(e).uuid),this.attenuationDistance!==void 0&&this.attenuationDistance!==1/0&&(n.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(n.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(n.size=this.size),this.shadowSide!==null&&(n.shadowSide=this.shadowSide),this.sizeAttenuation!==void 0&&(n.sizeAttenuation=this.sizeAttenuation),this.blending!==an&&(n.blending=this.blending),this.side!==E0&&(n.side=this.side),this.vertexColors===!0&&(n.vertexColors=!0),this.opacity<1&&(n.opacity=this.opacity),this.transparent===!0&&(n.transparent=!0),this.blendSrc!==sr&&(n.blendSrc=this.blendSrc),this.blendDst!==ar&&(n.blendDst=this.blendDst),this.blendEquation!==I0&&(n.blendEquation=this.blendEquation),this.blendSrcAlpha!==null&&(n.blendSrcAlpha=this.blendSrcAlpha),this.blendDstAlpha!==null&&(n.blendDstAlpha=this.blendDstAlpha),this.blendEquationAlpha!==null&&(n.blendEquationAlpha=this.blendEquationAlpha),this.blendColor&&this.blendColor.isColor&&(n.blendColor=this.blendColor.getHex()),this.blendAlpha!==0&&(n.blendAlpha=this.blendAlpha),this.depthFunc!==cn&&(n.depthFunc=this.depthFunc),this.depthTest===!1&&(n.depthTest=this.depthTest),this.depthWrite===!1&&(n.depthWrite=this.depthWrite),this.colorWrite===!1&&(n.colorWrite=this.colorWrite),this.stencilWriteMask!==255&&(n.stencilWriteMask=this.stencilWriteMask),this.stencilFunc!==gs&&(n.stencilFunc=this.stencilFunc),this.stencilRef!==0&&(n.stencilRef=this.stencilRef),this.stencilFuncMask!==255&&(n.stencilFuncMask=this.stencilFuncMask),this.stencilFail!==V0&&(n.stencilFail=this.stencilFail),this.stencilZFail!==V0&&(n.stencilZFail=this.stencilZFail),this.stencilZPass!==V0&&(n.stencilZPass=this.stencilZPass),this.stencilWrite===!0&&(n.stencilWrite=this.stencilWrite),this.rotation!==void 0&&this.rotation!==0&&(n.rotation=this.rotation),this.polygonOffset===!0&&(n.polygonOffset=!0),this.polygonOffsetFactor!==0&&(n.polygonOffsetFactor=this.polygonOffsetFactor),this.polygonOffsetUnits!==0&&(n.polygonOffsetUnits=this.polygonOffsetUnits),this.linewidth!==void 0&&this.linewidth!==1&&(n.linewidth=this.linewidth),this.dashSize!==void 0&&(n.dashSize=this.dashSize),this.gapSize!==void 0&&(n.gapSize=this.gapSize),this.scale!==void 0&&(n.scale=this.scale),this.dithering===!0&&(n.dithering=!0),this.alphaTest>0&&(n.alphaTest=this.alphaTest),this.alphaHash===!0&&(n.alphaHash=!0),this.alphaToCoverage===!0&&(n.alphaToCoverage=!0),this.premultipliedAlpha===!0&&(n.premultipliedAlpha=!0),this.forceSinglePass===!0&&(n.forceSinglePass=!0),this.wireframe===!0&&(n.wireframe=!0),this.wireframeLinewidth>1&&(n.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!=="round"&&(n.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!=="round"&&(n.wireframeLinejoin=this.wireframeLinejoin),this.flatShading===!0&&(n.flatShading=!0),this.visible===!1&&(n.visible=!1),this.toneMapped===!1&&(n.toneMapped=!1),this.fog===!1&&(n.fog=!1),Object.keys(this.userData).length>0&&(n.userData=this.userData);function r(s){const o=[];for(const a in s){const l=s[a];delete l.metadata,o.push(l)}return o}if(t){const s=r(e.textures),o=r(e.images);s.length>0&&(n.textures=s),o.length>0&&(n.images=o)}return n}clone(){return new this.constructor().copy(this)}copy(e){this.name=e.name,this.blending=e.blending,this.side=e.side,this.vertexColors=e.vertexColors,this.opacity=e.opacity,this.transparent=e.transparent,this.blendSrc=e.blendSrc,this.blendDst=e.blendDst,this.blendEquation=e.blendEquation,this.blendSrcAlpha=e.blendSrcAlpha,this.blendDstAlpha=e.blendDstAlpha,this.blendEquationAlpha=e.blendEquationAlpha,this.blendColor.copy(e.blendColor),this.blendAlpha=e.blendAlpha,this.depthFunc=e.depthFunc,this.depthTest=e.depthTest,this.depthWrite=e.depthWrite,this.stencilWriteMask=e.stencilWriteMask,this.stencilFunc=e.stencilFunc,this.stencilRef=e.stencilRef,this.stencilFuncMask=e.stencilFuncMask,this.stencilFail=e.stencilFail,this.stencilZFail=e.stencilZFail,this.stencilZPass=e.stencilZPass,this.stencilWrite=e.stencilWrite;const t=e.clippingPlanes;let n=null;if(t!==null){const r=t.length;n=new Array(r);for(let s=0;s!==r;++s)n[s]=t[s].clone()}return this.clippingPlanes=n,this.clipIntersection=e.clipIntersection,this.clipShadows=e.clipShadows,this.shadowSide=e.shadowSide,this.colorWrite=e.colorWrite,this.precision=e.precision,this.polygonOffset=e.polygonOffset,this.polygonOffsetFactor=e.polygonOffsetFactor,this.polygonOffsetUnits=e.polygonOffsetUnits,this.dithering=e.dithering,this.alphaTest=e.alphaTest,this.alphaHash=e.alphaHash,this.alphaToCoverage=e.alphaToCoverage,this.premultipliedAlpha=e.premultipliedAlpha,this.forceSinglePass=e.forceSinglePass,this.visible=e.visible,this.toneMapped=e.toneMapped,this.userData=JSON.parse(JSON.stringify(e.userData)),this}dispose(){this.dispatchEvent({type:"dispose"})}set needsUpdate(e){e===!0&&this.version++}onBuild(){console.warn("Material: onBuild() has been removed.")}}class Fa extends Nn{static get type(){return"MeshBasicMaterial"}constructor(e){super(),this.isMeshBasicMaterial=!0,this.color=new ke(16777215),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new l0,this.combine=_a,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.specularMap=e.specularMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.combine=e.combine,this.reflectivity=e.reflectivity,this.refractionRatio=e.refractionRatio,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.fog=e.fog,this}}const at=new F,$n=new Ke;class mt{constructor(e,t,n=!1){if(Array.isArray(e))throw new TypeError("THREE.BufferAttribute: array should be a Typed Array.");this.isBufferAttribute=!0,this.name="",this.array=e,this.itemSize=t,this.count=e!==void 0?e.length/t:0,this.normalized=n,this.usage=_s,this.updateRanges=[],this.gpuType=n0,this.version=0}onUploadCallback(){}set needsUpdate(e){e===!0&&this.version++}setUsage(e){return this.usage=e,this}addUpdateRange(e,t){this.updateRanges.push({start:e,count:t})}clearUpdateRanges(){this.updateRanges.length=0}copy(e){return this.name=e.name,this.array=new e.array.constructor(e.array),this.itemSize=e.itemSize,this.count=e.count,this.normalized=e.normalized,this.usage=e.usage,this.gpuType=e.gpuType,this}copyAt(e,t,n){e*=this.itemSize,n*=t.itemSize;for(let r=0,s=this.itemSize;r<s;r++)this.array[e+r]=t.array[n+r];return this}copyArray(e){return this.array.set(e),this}applyMatrix3(e){if(this.itemSize===2)for(let t=0,n=this.count;t<n;t++)$n.fromBufferAttribute(this,t),$n.applyMatrix3(e),this.setXY(t,$n.x,$n.y);else if(this.itemSize===3)for(let t=0,n=this.count;t<n;t++)at.fromBufferAttribute(this,t),at.applyMatrix3(e),this.setXYZ(t,at.x,at.y,at.z);return this}applyMatrix4(e){for(let t=0,n=this.count;t<n;t++)at.fromBufferAttribute(this,t),at.applyMatrix4(e),this.setXYZ(t,at.x,at.y,at.z);return this}applyNormalMatrix(e){for(let t=0,n=this.count;t<n;t++)at.fromBufferAttribute(this,t),at.applyNormalMatrix(e),this.setXYZ(t,at.x,at.y,at.z);return this}transformDirection(e){for(let t=0,n=this.count;t<n;t++)at.fromBufferAttribute(this,t),at.transformDirection(e),this.setXYZ(t,at.x,at.y,at.z);return this}set(e,t=0){return this.array.set(e,t),this}getComponent(e,t){let n=this.array[e*this.itemSize+t];return this.normalized&&(n=Sn(n,this.array)),n}setComponent(e,t,n){return this.normalized&&(n=_t(n,this.array)),this.array[e*this.itemSize+t]=n,this}getX(e){let t=this.array[e*this.itemSize];return this.normalized&&(t=Sn(t,this.array)),t}setX(e,t){return this.normalized&&(t=_t(t,this.array)),this.array[e*this.itemSize]=t,this}getY(e){let t=this.array[e*this.itemSize+1];return this.normalized&&(t=Sn(t,this.array)),t}setY(e,t){return this.normalized&&(t=_t(t,this.array)),this.array[e*this.itemSize+1]=t,this}getZ(e){let t=this.array[e*this.itemSize+2];return this.normalized&&(t=Sn(t,this.array)),t}setZ(e,t){return this.normalized&&(t=_t(t,this.array)),this.array[e*this.itemSize+2]=t,this}getW(e){let t=this.array[e*this.itemSize+3];return this.normalized&&(t=Sn(t,this.array)),t}setW(e,t){return this.normalized&&(t=_t(t,this.array)),this.array[e*this.itemSize+3]=t,this}setXY(e,t,n){return e*=this.itemSize,this.normalized&&(t=_t(t,this.array),n=_t(n,this.array)),this.array[e+0]=t,this.array[e+1]=n,this}setXYZ(e,t,n,r){return e*=this.itemSize,this.normalized&&(t=_t(t,this.array),n=_t(n,this.array),r=_t(r,this.array)),this.array[e+0]=t,this.array[e+1]=n,this.array[e+2]=r,this}setXYZW(e,t,n,r,s){return e*=this.itemSize,this.normalized&&(t=_t(t,this.array),n=_t(n,this.array),r=_t(r,this.array),s=_t(s,this.array)),this.array[e+0]=t,this.array[e+1]=n,this.array[e+2]=r,this.array[e+3]=s,this}onUpload(e){return this.onUploadCallback=e,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){const e={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return this.name!==""&&(e.name=this.name),this.usage!==_s&&(e.usage=this.usage),e}}class Oa extends mt{constructor(e,t,n){super(new Uint16Array(e),t,n)}}class Ba extends mt{constructor(e,t,n){super(new Uint32Array(e),t,n)}}class B0 extends mt{constructor(e,t,n){super(new Float32Array(e),t,n)}}let ml=0;const Rt=new st,$i=new St,J0=new F,bt=new In,Tn=new In,ct=new F;class kt extends gn{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:ml++}),this.uuid=Dn(),this.name="",this.type="BufferGeometry",this.index=null,this.indirect=null,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={}}getIndex(){return this.index}setIndex(e){return Array.isArray(e)?this.index=new(Pa(e)?Ba:Oa)(e,1):this.index=e,this}setIndirect(e){return this.indirect=e,this}getIndirect(){return this.indirect}getAttribute(e){return this.attributes[e]}setAttribute(e,t){return this.attributes[e]=t,this}deleteAttribute(e){return delete this.attributes[e],this}hasAttribute(e){return this.attributes[e]!==void 0}addGroup(e,t,n=0){this.groups.push({start:e,count:t,materialIndex:n})}clearGroups(){this.groups=[]}setDrawRange(e,t){this.drawRange.start=e,this.drawRange.count=t}applyMatrix4(e){const t=this.attributes.position;t!==void 0&&(t.applyMatrix4(e),t.needsUpdate=!0);const n=this.attributes.normal;if(n!==void 0){const s=new Pe().getNormalMatrix(e);n.applyNormalMatrix(s),n.needsUpdate=!0}const r=this.attributes.tangent;return r!==void 0&&(r.transformDirection(e),r.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this}applyQuaternion(e){return Rt.makeRotationFromQuaternion(e),this.applyMatrix4(Rt),this}rotateX(e){return Rt.makeRotationX(e),this.applyMatrix4(Rt),this}rotateY(e){return Rt.makeRotationY(e),this.applyMatrix4(Rt),this}rotateZ(e){return Rt.makeRotationZ(e),this.applyMatrix4(Rt),this}translate(e,t,n){return Rt.makeTranslation(e,t,n),this.applyMatrix4(Rt),this}scale(e,t,n){return Rt.makeScale(e,t,n),this.applyMatrix4(Rt),this}lookAt(e){return $i.lookAt(e),$i.updateMatrix(),this.applyMatrix4($i.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(J0).negate(),this.translate(J0.x,J0.y,J0.z),this}setFromPoints(e){const t=this.getAttribute("position");if(t===void 0){const n=[];for(let r=0,s=e.length;r<s;r++){const o=e[r];n.push(o.x,o.y,o.z||0)}this.setAttribute("position",new B0(n,3))}else{for(let n=0,r=t.count;n<r;n++){const s=e[n];t.setXYZ(n,s.x,s.y,s.z||0)}e.length>t.count&&console.warn("THREE.BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry."),t.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new In);const e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.",this),this.boundingBox.set(new F(-1/0,-1/0,-1/0),new F(1/0,1/0,1/0));return}if(e!==void 0){if(this.boundingBox.setFromBufferAttribute(e),t)for(let n=0,r=t.length;n<r;n++){const s=t[n];bt.setFromBufferAttribute(s),this.morphTargetsRelative?(ct.addVectors(this.boundingBox.min,bt.min),this.boundingBox.expandByPoint(ct),ct.addVectors(this.boundingBox.max,bt.max),this.boundingBox.expandByPoint(ct)):(this.boundingBox.expandByPoint(bt.min),this.boundingBox.expandByPoint(bt.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&console.error('THREE.BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.',this)}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new Si);const e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.",this),this.boundingSphere.set(new F,1/0);return}if(e){const n=this.boundingSphere.center;if(bt.setFromBufferAttribute(e),t)for(let s=0,o=t.length;s<o;s++){const a=t[s];Tn.setFromBufferAttribute(a),this.morphTargetsRelative?(ct.addVectors(bt.min,Tn.min),bt.expandByPoint(ct),ct.addVectors(bt.max,Tn.max),bt.expandByPoint(ct)):(bt.expandByPoint(Tn.min),bt.expandByPoint(Tn.max))}bt.getCenter(n);let r=0;for(let s=0,o=e.count;s<o;s++)ct.fromBufferAttribute(e,s),r=Math.max(r,n.distanceToSquared(ct));if(t)for(let s=0,o=t.length;s<o;s++){const a=t[s],l=this.morphTargetsRelative;for(let u=0,h=a.count;u<h;u++)ct.fromBufferAttribute(a,u),l&&(J0.fromBufferAttribute(e,u),ct.add(J0)),r=Math.max(r,n.distanceToSquared(ct))}this.boundingSphere.radius=Math.sqrt(r),isNaN(this.boundingSphere.radius)&&console.error('THREE.BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.',this)}}computeTangents(){const e=this.index,t=this.attributes;if(e===null||t.position===void 0||t.normal===void 0||t.uv===void 0){console.error("THREE.BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)");return}const n=t.position,r=t.normal,s=t.uv;this.hasAttribute("tangent")===!1&&this.setAttribute("tangent",new mt(new Float32Array(4*n.count),4));const o=this.getAttribute("tangent"),a=[],l=[];for(let C=0;C<n.count;C++)a[C]=new F,l[C]=new F;const u=new F,h=new F,f=new F,d=new Ke,m=new Ke,g=new Ke,M=new F,p=new F;function c(C,x,v){u.fromBufferAttribute(n,C),h.fromBufferAttribute(n,x),f.fromBufferAttribute(n,v),d.fromBufferAttribute(s,C),m.fromBufferAttribute(s,x),g.fromBufferAttribute(s,v),h.sub(u),f.sub(u),m.sub(d),g.sub(d);const w=1/(m.x*g.y-g.x*m.y);isFinite(w)&&(M.copy(h).multiplyScalar(g.y).addScaledVector(f,-m.y).multiplyScalar(w),p.copy(f).multiplyScalar(m.x).addScaledVector(h,-g.x).multiplyScalar(w),a[C].add(M),a[x].add(M),a[v].add(M),l[C].add(p),l[x].add(p),l[v].add(p))}let b=this.groups;b.length===0&&(b=[{start:0,count:e.count}]);for(let C=0,x=b.length;C<x;++C){const v=b[C],w=v.start,H=v.count;for(let B=w,X=w+H;B<X;B+=3)c(e.getX(B+0),e.getX(B+1),e.getX(B+2))}const y=new F,E=new F,I=new F,R=new F;function A(C){I.fromBufferAttribute(r,C),R.copy(I);const x=a[C];y.copy(x),y.sub(I.multiplyScalar(I.dot(x))).normalize(),E.crossVectors(R,x);const w=E.dot(l[C])<0?-1:1;o.setXYZW(C,y.x,y.y,y.z,w)}for(let C=0,x=b.length;C<x;++C){const v=b[C],w=v.start,H=v.count;for(let B=w,X=w+H;B<X;B+=3)A(e.getX(B+0)),A(e.getX(B+1)),A(e.getX(B+2))}}computeVertexNormals(){const e=this.index,t=this.getAttribute("position");if(t!==void 0){let n=this.getAttribute("normal");if(n===void 0)n=new mt(new Float32Array(t.count*3),3),this.setAttribute("normal",n);else for(let d=0,m=n.count;d<m;d++)n.setXYZ(d,0,0,0);const r=new F,s=new F,o=new F,a=new F,l=new F,u=new F,h=new F,f=new F;if(e)for(let d=0,m=e.count;d<m;d+=3){const g=e.getX(d+0),M=e.getX(d+1),p=e.getX(d+2);r.fromBufferAttribute(t,g),s.fromBufferAttribute(t,M),o.fromBufferAttribute(t,p),h.subVectors(o,s),f.subVectors(r,s),h.cross(f),a.fromBufferAttribute(n,g),l.fromBufferAttribute(n,M),u.fromBufferAttribute(n,p),a.add(h),l.add(h),u.add(h),n.setXYZ(g,a.x,a.y,a.z),n.setXYZ(M,l.x,l.y,l.z),n.setXYZ(p,u.x,u.y,u.z)}else for(let d=0,m=t.count;d<m;d+=3)r.fromBufferAttribute(t,d+0),s.fromBufferAttribute(t,d+1),o.fromBufferAttribute(t,d+2),h.subVectors(o,s),f.subVectors(r,s),h.cross(f),n.setXYZ(d+0,h.x,h.y,h.z),n.setXYZ(d+1,h.x,h.y,h.z),n.setXYZ(d+2,h.x,h.y,h.z);this.normalizeNormals(),n.needsUpdate=!0}}normalizeNormals(){const e=this.attributes.normal;for(let t=0,n=e.count;t<n;t++)ct.fromBufferAttribute(e,t),ct.normalize(),e.setXYZ(t,ct.x,ct.y,ct.z)}toNonIndexed(){function e(a,l){const u=a.array,h=a.itemSize,f=a.normalized,d=new u.constructor(l.length*h);let m=0,g=0;for(let M=0,p=l.length;M<p;M++){a.isInterleavedBufferAttribute?m=l[M]*a.data.stride+a.offset:m=l[M]*h;for(let c=0;c<h;c++)d[g++]=u[m++]}return new mt(d,h,f)}if(this.index===null)return console.warn("THREE.BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed."),this;const t=new kt,n=this.index.array,r=this.attributes;for(const a in r){const l=r[a],u=e(l,n);t.setAttribute(a,u)}const s=this.morphAttributes;for(const a in s){const l=[],u=s[a];for(let h=0,f=u.length;h<f;h++){const d=u[h],m=e(d,n);l.push(m)}t.morphAttributes[a]=l}t.morphTargetsRelative=this.morphTargetsRelative;const o=this.groups;for(let a=0,l=o.length;a<l;a++){const u=o[a];t.addGroup(u.start,u.count,u.materialIndex)}return t}toJSON(){const e={metadata:{version:4.6,type:"BufferGeometry",generator:"BufferGeometry.toJSON"}};if(e.uuid=this.uuid,e.type=this.type,this.name!==""&&(e.name=this.name),Object.keys(this.userData).length>0&&(e.userData=this.userData),this.parameters!==void 0){const l=this.parameters;for(const u in l)l[u]!==void 0&&(e[u]=l[u]);return e}e.data={attributes:{}};const t=this.index;t!==null&&(e.data.index={type:t.array.constructor.name,array:Array.prototype.slice.call(t.array)});const n=this.attributes;for(const l in n){const u=n[l];e.data.attributes[l]=u.toJSON(e.data)}const r={};let s=!1;for(const l in this.morphAttributes){const u=this.morphAttributes[l],h=[];for(let f=0,d=u.length;f<d;f++){const m=u[f];h.push(m.toJSON(e.data))}h.length>0&&(r[l]=h,s=!0)}s&&(e.data.morphAttributes=r,e.data.morphTargetsRelative=this.morphTargetsRelative);const o=this.groups;o.length>0&&(e.data.groups=JSON.parse(JSON.stringify(o)));const a=this.boundingSphere;return a!==null&&(e.data.boundingSphere={center:a.center.toArray(),radius:a.radius}),e}clone(){return new this.constructor().copy(this)}copy(e){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;const t={};this.name=e.name;const n=e.index;n!==null&&this.setIndex(n.clone(t));const r=e.attributes;for(const u in r){const h=r[u];this.setAttribute(u,h.clone(t))}const s=e.morphAttributes;for(const u in s){const h=[],f=s[u];for(let d=0,m=f.length;d<m;d++)h.push(f[d].clone(t));this.morphAttributes[u]=h}this.morphTargetsRelative=e.morphTargetsRelative;const o=e.groups;for(let u=0,h=o.length;u<h;u++){const f=o[u];this.addGroup(f.start,f.count,f.materialIndex)}const a=e.boundingBox;a!==null&&(this.boundingBox=a.clone());const l=e.boundingSphere;return l!==null&&(this.boundingSphere=l.clone()),this.drawRange.start=e.drawRange.start,this.drawRange.count=e.drawRange.count,this.userData=e.userData,this}dispose(){this.dispatchEvent({type:"dispose"})}}const Is=new st,A0=new Ua,Kn=new Si,Ns=new F,Zn=new F,jn=new F,Jn=new F,Ki=new F,Qn=new F,Fs=new F,ei=new F;class r0 extends St{constructor(e=new kt,t=new Fa){super(),this.isMesh=!0,this.type="Mesh",this.geometry=e,this.material=t,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),e.morphTargetInfluences!==void 0&&(this.morphTargetInfluences=e.morphTargetInfluences.slice()),e.morphTargetDictionary!==void 0&&(this.morphTargetDictionary=Object.assign({},e.morphTargetDictionary)),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}updateMorphTargets(){const t=this.geometry.morphAttributes,n=Object.keys(t);if(n.length>0){const r=t[n[0]];if(r!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let s=0,o=r.length;s<o;s++){const a=r[s].name||String(s);this.morphTargetInfluences.push(0),this.morphTargetDictionary[a]=s}}}}getVertexPosition(e,t){const n=this.geometry,r=n.attributes.position,s=n.morphAttributes.position,o=n.morphTargetsRelative;t.fromBufferAttribute(r,e);const a=this.morphTargetInfluences;if(s&&a){Qn.set(0,0,0);for(let l=0,u=s.length;l<u;l++){const h=a[l],f=s[l];h!==0&&(Ki.fromBufferAttribute(f,e),o?Qn.addScaledVector(Ki,h):Qn.addScaledVector(Ki.sub(t),h))}t.add(Qn)}return t}raycast(e,t){const n=this.geometry,r=this.material,s=this.matrixWorld;r!==void 0&&(n.boundingSphere===null&&n.computeBoundingSphere(),Kn.copy(n.boundingSphere),Kn.applyMatrix4(s),A0.copy(e.ray).recast(e.near),!(Kn.containsPoint(A0.origin)===!1&&(A0.intersectSphere(Kn,Ns)===null||A0.origin.distanceToSquared(Ns)>(e.far-e.near)**2))&&(Is.copy(s).invert(),A0.copy(e.ray).applyMatrix4(Is),!(n.boundingBox!==null&&A0.intersectsBox(n.boundingBox)===!1)&&this._computeIntersections(e,t,A0)))}_computeIntersections(e,t,n){let r;const s=this.geometry,o=this.material,a=s.index,l=s.attributes.position,u=s.attributes.uv,h=s.attributes.uv1,f=s.attributes.normal,d=s.groups,m=s.drawRange;if(a!==null)if(Array.isArray(o))for(let g=0,M=d.length;g<M;g++){const p=d[g],c=o[p.materialIndex],b=Math.max(p.start,m.start),y=Math.min(a.count,Math.min(p.start+p.count,m.start+m.count));for(let E=b,I=y;E<I;E+=3){const R=a.getX(E),A=a.getX(E+1),C=a.getX(E+2);r=ti(this,c,e,n,u,h,f,R,A,C),r&&(r.faceIndex=Math.floor(E/3),r.face.materialIndex=p.materialIndex,t.push(r))}}else{const g=Math.max(0,m.start),M=Math.min(a.count,m.start+m.count);for(let p=g,c=M;p<c;p+=3){const b=a.getX(p),y=a.getX(p+1),E=a.getX(p+2);r=ti(this,o,e,n,u,h,f,b,y,E),r&&(r.faceIndex=Math.floor(p/3),t.push(r))}}else if(l!==void 0)if(Array.isArray(o))for(let g=0,M=d.length;g<M;g++){const p=d[g],c=o[p.materialIndex],b=Math.max(p.start,m.start),y=Math.min(l.count,Math.min(p.start+p.count,m.start+m.count));for(let E=b,I=y;E<I;E+=3){const R=E,A=E+1,C=E+2;r=ti(this,c,e,n,u,h,f,R,A,C),r&&(r.faceIndex=Math.floor(E/3),r.face.materialIndex=p.materialIndex,t.push(r))}}else{const g=Math.max(0,m.start),M=Math.min(l.count,m.start+m.count);for(let p=g,c=M;p<c;p+=3){const b=p,y=p+1,E=p+2;r=ti(this,o,e,n,u,h,f,b,y,E),r&&(r.faceIndex=Math.floor(p/3),t.push(r))}}}}function gl(i,e,t,n,r,s,o,a){let l;if(e.side===xt?l=n.intersectTriangle(o,s,r,!0,a):l=n.intersectTriangle(r,s,o,e.side===E0,a),l===null)return null;ei.copy(a),ei.applyMatrix4(i.matrixWorld);const u=t.ray.origin.distanceTo(ei);return u<t.near||u>t.far?null:{distance:u,point:ei.clone(),object:i}}function ti(i,e,t,n,r,s,o,a,l,u){i.getVertexPosition(a,Zn),i.getVertexPosition(l,jn),i.getVertexPosition(u,Jn);const h=gl(i,e,t,n,Zn,jn,Jn,Fs);if(h){const f=new F;Ot.getBarycoord(Fs,Zn,jn,Jn,f),r&&(h.uv=Ot.getInterpolatedAttribute(r,a,l,u,f,new Ke)),s&&(h.uv1=Ot.getInterpolatedAttribute(s,a,l,u,f,new Ke)),o&&(h.normal=Ot.getInterpolatedAttribute(o,a,l,u,f,new F),h.normal.dot(n.direction)>0&&h.normal.multiplyScalar(-1));const d={a,b:l,c:u,normal:new F,materialIndex:0};Ot.getNormal(Zn,jn,Jn,d.normal),h.face=d,h.barycoord=f}return h}class Fn extends kt{constructor(e=1,t=1,n=1,r=1,s=1,o=1){super(),this.type="BoxGeometry",this.parameters={width:e,height:t,depth:n,widthSegments:r,heightSegments:s,depthSegments:o};const a=this;r=Math.floor(r),s=Math.floor(s),o=Math.floor(o);const l=[],u=[],h=[],f=[];let d=0,m=0;g("z","y","x",-1,-1,n,t,e,o,s,0),g("z","y","x",1,-1,n,t,-e,o,s,1),g("x","z","y",1,1,e,n,t,r,o,2),g("x","z","y",1,-1,e,n,-t,r,o,3),g("x","y","z",1,-1,e,t,n,r,s,4),g("x","y","z",-1,-1,e,t,-n,r,s,5),this.setIndex(l),this.setAttribute("position",new B0(u,3)),this.setAttribute("normal",new B0(h,3)),this.setAttribute("uv",new B0(f,2));function g(M,p,c,b,y,E,I,R,A,C,x){const v=E/A,w=I/C,H=E/2,B=I/2,X=R/2,K=A+1,k=C+1;let j=0,V=0;const re=new F;for(let ue=0;ue<k;ue++){const Me=ue*w-B;for(let Ue=0;Ue<K;Ue++){const $e=Ue*v-H;re[M]=$e*b,re[p]=Me*y,re[c]=X,u.push(re.x,re.y,re.z),re[M]=0,re[p]=0,re[c]=R>0?1:-1,h.push(re.x,re.y,re.z),f.push(Ue/A),f.push(1-ue/C),j+=1}}for(let ue=0;ue<C;ue++)for(let Me=0;Me<A;Me++){const Ue=d+Me+K*ue,$e=d+Me+K*(ue+1),q=d+(Me+1)+K*(ue+1),te=d+(Me+1)+K*ue;l.push(Ue,$e,te),l.push($e,q,te),V+=6}a.addGroup(m,V,x),m+=V,d+=j}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Fn(e.width,e.height,e.depth,e.widthSegments,e.heightSegments,e.depthSegments)}}function pn(i){const e={};for(const t in i){e[t]={};for(const n in i[t]){const r=i[t][n];r&&(r.isColor||r.isMatrix3||r.isMatrix4||r.isVector2||r.isVector3||r.isVector4||r.isTexture||r.isQuaternion)?r.isRenderTargetTexture?(console.warn("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),e[t][n]=null):e[t][n]=r.clone():Array.isArray(r)?e[t][n]=r.slice():e[t][n]=r}}return e}function ft(i){const e={};for(let t=0;t<i.length;t++){const n=pn(i[t]);for(const r in n)e[r]=n[r]}return e}function _l(i){const e=[];for(let t=0;t<i.length;t++)e.push(i[t].clone());return e}function za(i){const e=i.getRenderTarget();return e===null?i.outputColorSpace:e.isXRRenderTarget===!0?e.texture.colorSpace:He.workingColorSpace}const vl={clone:pn,merge:ft};var xl=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,Ml=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`;class Wt extends Nn{static get type(){return"ShaderMaterial"}constructor(e){super(),this.isShaderMaterial=!0,this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=xl,this.fragmentShader=Ml,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,e!==void 0&&this.setValues(e)}copy(e){return super.copy(e),this.fragmentShader=e.fragmentShader,this.vertexShader=e.vertexShader,this.uniforms=pn(e.uniforms),this.uniformsGroups=_l(e.uniformsGroups),this.defines=Object.assign({},e.defines),this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.fog=e.fog,this.lights=e.lights,this.clipping=e.clipping,this.extensions=Object.assign({},e.extensions),this.glslVersion=e.glslVersion,this}toJSON(e){const t=super.toJSON(e);t.glslVersion=this.glslVersion,t.uniforms={};for(const r in this.uniforms){const o=this.uniforms[r].value;o&&o.isTexture?t.uniforms[r]={type:"t",value:o.toJSON(e).uuid}:o&&o.isColor?t.uniforms[r]={type:"c",value:o.getHex()}:o&&o.isVector2?t.uniforms[r]={type:"v2",value:o.toArray()}:o&&o.isVector3?t.uniforms[r]={type:"v3",value:o.toArray()}:o&&o.isVector4?t.uniforms[r]={type:"v4",value:o.toArray()}:o&&o.isMatrix3?t.uniforms[r]={type:"m3",value:o.toArray()}:o&&o.isMatrix4?t.uniforms[r]={type:"m4",value:o.toArray()}:t.uniforms[r]={value:o}}Object.keys(this.defines).length>0&&(t.defines=this.defines),t.vertexShader=this.vertexShader,t.fragmentShader=this.fragmentShader,t.lights=this.lights,t.clipping=this.clipping;const n={};for(const r in this.extensions)this.extensions[r]===!0&&(n[r]=!0);return Object.keys(n).length>0&&(t.extensions=n),t}}class Ha extends St{constructor(){super(),this.isCamera=!0,this.type="Camera",this.matrixWorldInverse=new st,this.projectionMatrix=new st,this.projectionMatrixInverse=new st,this.coordinateSystem=i0}copy(e,t){return super.copy(e,t),this.matrixWorldInverse.copy(e.matrixWorldInverse),this.projectionMatrix.copy(e.projectionMatrix),this.projectionMatrixInverse.copy(e.projectionMatrixInverse),this.coordinateSystem=e.coordinateSystem,this}getWorldDirection(e){return super.getWorldDirection(e).negate()}updateMatrixWorld(e){super.updateMatrixWorld(e),this.matrixWorldInverse.copy(this.matrixWorld).invert()}updateWorldMatrix(e,t){super.updateWorldMatrix(e,t),this.matrixWorldInverse.copy(this.matrixWorld).invert()}clone(){return new this.constructor().copy(this)}}const g0=new F,Os=new Ke,Bs=new Ke;class Tt extends Ha{constructor(e=50,t=1,n=.1,r=2e3){super(),this.isPerspectiveCamera=!0,this.type="PerspectiveCamera",this.fov=e,this.zoom=1,this.near=n,this.far=r,this.focus=10,this.aspect=t,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.fov=e.fov,this.zoom=e.zoom,this.near=e.near,this.far=e.far,this.focus=e.focus,this.aspect=e.aspect,this.view=e.view===null?null:Object.assign({},e.view),this.filmGauge=e.filmGauge,this.filmOffset=e.filmOffset,this}setFocalLength(e){const t=.5*this.getFilmHeight()/e;this.fov=Wr*2*Math.atan(t),this.updateProjectionMatrix()}getFocalLength(){const e=Math.tan(Ci*.5*this.fov);return .5*this.getFilmHeight()/e}getEffectiveFOV(){return Wr*2*Math.atan(Math.tan(Ci*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(e,t,n){g0.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),t.set(g0.x,g0.y).multiplyScalar(-e/g0.z),g0.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),n.set(g0.x,g0.y).multiplyScalar(-e/g0.z)}getViewSize(e,t){return this.getViewBounds(e,Os,Bs),t.subVectors(Bs,Os)}setViewOffset(e,t,n,r,s,o){this.aspect=e/t,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=n,this.view.offsetY=r,this.view.width=s,this.view.height=o,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=this.near;let t=e*Math.tan(Ci*.5*this.fov)/this.zoom,n=2*t,r=this.aspect*n,s=-.5*r;const o=this.view;if(this.view!==null&&this.view.enabled){const l=o.fullWidth,u=o.fullHeight;s+=o.offsetX*r/l,t-=o.offsetY*n/u,r*=o.width/l,n*=o.height/u}const a=this.filmOffset;a!==0&&(s+=e*a/this.getFilmWidth()),this.projectionMatrix.makePerspective(s,s+r,t,t-n,e,this.far,this.coordinateSystem),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const t=super.toJSON(e);return t.object.fov=this.fov,t.object.zoom=this.zoom,t.object.near=this.near,t.object.far=this.far,t.object.focus=this.focus,t.object.aspect=this.aspect,this.view!==null&&(t.object.view=Object.assign({},this.view)),t.object.filmGauge=this.filmGauge,t.object.filmOffset=this.filmOffset,t}}const Q0=-90,en=1;class Sl extends St{constructor(e,t,n){super(),this.type="CubeCamera",this.renderTarget=n,this.coordinateSystem=null,this.activeMipmapLevel=0;const r=new Tt(Q0,en,e,t);r.layers=this.layers,this.add(r);const s=new Tt(Q0,en,e,t);s.layers=this.layers,this.add(s);const o=new Tt(Q0,en,e,t);o.layers=this.layers,this.add(o);const a=new Tt(Q0,en,e,t);a.layers=this.layers,this.add(a);const l=new Tt(Q0,en,e,t);l.layers=this.layers,this.add(l);const u=new Tt(Q0,en,e,t);u.layers=this.layers,this.add(u)}updateCoordinateSystem(){const e=this.coordinateSystem,t=this.children.concat(),[n,r,s,o,a,l]=t;for(const u of t)this.remove(u);if(e===i0)n.up.set(0,1,0),n.lookAt(1,0,0),r.up.set(0,1,0),r.lookAt(-1,0,0),s.up.set(0,0,-1),s.lookAt(0,1,0),o.up.set(0,0,1),o.lookAt(0,-1,0),a.up.set(0,1,0),a.lookAt(0,0,1),l.up.set(0,1,0),l.lookAt(0,0,-1);else if(e===mi)n.up.set(0,-1,0),n.lookAt(-1,0,0),r.up.set(0,-1,0),r.lookAt(1,0,0),s.up.set(0,0,1),s.lookAt(0,1,0),o.up.set(0,0,-1),o.lookAt(0,-1,0),a.up.set(0,-1,0),a.lookAt(0,0,1),l.up.set(0,-1,0),l.lookAt(0,0,-1);else throw new Error("THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: "+e);for(const u of t)this.add(u),u.updateMatrixWorld()}update(e,t){this.parent===null&&this.updateMatrixWorld();const{renderTarget:n,activeMipmapLevel:r}=this;this.coordinateSystem!==e.coordinateSystem&&(this.coordinateSystem=e.coordinateSystem,this.updateCoordinateSystem());const[s,o,a,l,u,h]=this.children,f=e.getRenderTarget(),d=e.getActiveCubeFace(),m=e.getActiveMipmapLevel(),g=e.xr.enabled;e.xr.enabled=!1;const M=n.texture.generateMipmaps;n.texture.generateMipmaps=!1,e.setRenderTarget(n,0,r),e.render(t,s),e.setRenderTarget(n,1,r),e.render(t,o),e.setRenderTarget(n,2,r),e.render(t,a),e.setRenderTarget(n,3,r),e.render(t,l),e.setRenderTarget(n,4,r),e.render(t,u),n.texture.generateMipmaps=M,e.setRenderTarget(n,5,r),e.render(t,h),e.setRenderTarget(f,d,m),e.xr.enabled=g,n.texture.needsPMREMUpdate=!0}}class Ga extends Mt{constructor(e,t,n,r,s,o,a,l,u,h){e=e!==void 0?e:[],t=t!==void 0?t:un,super(e,t,n,r,s,o,a,l,u,h),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(e){this.image=e}}class El extends H0{constructor(e=1,t={}){super(e,e,t),this.isWebGLCubeRenderTarget=!0;const n={width:e,height:e,depth:1},r=[n,n,n,n,n,n];this.texture=new Ga(r,t.mapping,t.wrapS,t.wrapT,t.magFilter,t.minFilter,t.format,t.type,t.anisotropy,t.colorSpace),this.texture.isRenderTargetTexture=!0,this.texture.generateMipmaps=t.generateMipmaps!==void 0?t.generateMipmaps:!1,this.texture.minFilter=t.minFilter!==void 0?t.minFilter:Vt}fromEquirectangularTexture(e,t){this.texture.type=t.type,this.texture.colorSpace=t.colorSpace,this.texture.generateMipmaps=t.generateMipmaps,this.texture.minFilter=t.minFilter,this.texture.magFilter=t.magFilter;const n={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},r=new Fn(5,5,5),s=new Wt({name:"CubemapFromEquirect",uniforms:pn(n.uniforms),vertexShader:n.vertexShader,fragmentShader:n.fragmentShader,side:xt,blending:M0});s.uniforms.tEquirect.value=t;const o=new r0(r,s),a=t.minFilter;return t.minFilter===O0&&(t.minFilter=Vt),new Sl(1,10,this).update(e,o),t.minFilter=a,o.geometry.dispose(),o.material.dispose(),this}clear(e,t,n,r){const s=e.getRenderTarget();for(let o=0;o<6;o++)e.setRenderTarget(this,o),e.clear(t,n,r);e.setRenderTarget(s)}}const Zi=new F,yl=new F,bl=new Pe;class P0{constructor(e=new F(1,0,0),t=0){this.isPlane=!0,this.normal=e,this.constant=t}set(e,t){return this.normal.copy(e),this.constant=t,this}setComponents(e,t,n,r){return this.normal.set(e,t,n),this.constant=r,this}setFromNormalAndCoplanarPoint(e,t){return this.normal.copy(e),this.constant=-t.dot(this.normal),this}setFromCoplanarPoints(e,t,n){const r=Zi.subVectors(n,t).cross(yl.subVectors(e,t)).normalize();return this.setFromNormalAndCoplanarPoint(r,e),this}copy(e){return this.normal.copy(e.normal),this.constant=e.constant,this}normalize(){const e=1/this.normal.length();return this.normal.multiplyScalar(e),this.constant*=e,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(e){return this.normal.dot(e)+this.constant}distanceToSphere(e){return this.distanceToPoint(e.center)-e.radius}projectPoint(e,t){return t.copy(e).addScaledVector(this.normal,-this.distanceToPoint(e))}intersectLine(e,t){const n=e.delta(Zi),r=this.normal.dot(n);if(r===0)return this.distanceToPoint(e.start)===0?t.copy(e.start):null;const s=-(e.start.dot(this.normal)+this.constant)/r;return s<0||s>1?null:t.copy(e.start).addScaledVector(n,s)}intersectsLine(e){const t=this.distanceToPoint(e.start),n=this.distanceToPoint(e.end);return t<0&&n>0||n<0&&t>0}intersectsBox(e){return e.intersectsPlane(this)}intersectsSphere(e){return e.intersectsPlane(this)}coplanarPoint(e){return e.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(e,t){const n=t||bl.getNormalMatrix(e),r=this.coplanarPoint(Zi).applyMatrix4(e),s=this.normal.applyMatrix3(n).normalize();return this.constant=-r.dot(s),this}translate(e){return this.constant-=e.dot(this.normal),this}equals(e){return e.normal.equals(this.normal)&&e.constant===this.constant}clone(){return new this.constructor().copy(this)}}const w0=new Si,ni=new F;class Va{constructor(e=new P0,t=new P0,n=new P0,r=new P0,s=new P0,o=new P0){this.planes=[e,t,n,r,s,o]}set(e,t,n,r,s,o){const a=this.planes;return a[0].copy(e),a[1].copy(t),a[2].copy(n),a[3].copy(r),a[4].copy(s),a[5].copy(o),this}copy(e){const t=this.planes;for(let n=0;n<6;n++)t[n].copy(e.planes[n]);return this}setFromProjectionMatrix(e,t=i0){const n=this.planes,r=e.elements,s=r[0],o=r[1],a=r[2],l=r[3],u=r[4],h=r[5],f=r[6],d=r[7],m=r[8],g=r[9],M=r[10],p=r[11],c=r[12],b=r[13],y=r[14],E=r[15];if(n[0].setComponents(l-s,d-u,p-m,E-c).normalize(),n[1].setComponents(l+s,d+u,p+m,E+c).normalize(),n[2].setComponents(l+o,d+h,p+g,E+b).normalize(),n[3].setComponents(l-o,d-h,p-g,E-b).normalize(),n[4].setComponents(l-a,d-f,p-M,E-y).normalize(),t===i0)n[5].setComponents(l+a,d+f,p+M,E+y).normalize();else if(t===mi)n[5].setComponents(a,f,M,y).normalize();else throw new Error("THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: "+t);return this}intersectsObject(e){if(e.boundingSphere!==void 0)e.boundingSphere===null&&e.computeBoundingSphere(),w0.copy(e.boundingSphere).applyMatrix4(e.matrixWorld);else{const t=e.geometry;t.boundingSphere===null&&t.computeBoundingSphere(),w0.copy(t.boundingSphere).applyMatrix4(e.matrixWorld)}return this.intersectsSphere(w0)}intersectsSprite(e){return w0.center.set(0,0,0),w0.radius=.7071067811865476,w0.applyMatrix4(e.matrixWorld),this.intersectsSphere(w0)}intersectsSphere(e){const t=this.planes,n=e.center,r=-e.radius;for(let s=0;s<6;s++)if(t[s].distanceToPoint(n)<r)return!1;return!0}intersectsBox(e){const t=this.planes;for(let n=0;n<6;n++){const r=t[n];if(ni.x=r.normal.x>0?e.max.x:e.min.x,ni.y=r.normal.y>0?e.max.y:e.min.y,ni.z=r.normal.z>0?e.max.z:e.min.z,r.distanceToPoint(ni)<0)return!1}return!0}containsPoint(e){const t=this.planes;for(let n=0;n<6;n++)if(t[n].distanceToPoint(e)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}}function ka(){let i=null,e=!1,t=null,n=null;function r(s,o){t(s,o),n=i.requestAnimationFrame(r)}return{start:function(){e!==!0&&t!==null&&(n=i.requestAnimationFrame(r),e=!0)},stop:function(){i.cancelAnimationFrame(n),e=!1},setAnimationLoop:function(s){t=s},setContext:function(s){i=s}}}function Tl(i){const e=new WeakMap;function t(a,l){const u=a.array,h=a.usage,f=u.byteLength,d=i.createBuffer();i.bindBuffer(l,d),i.bufferData(l,u,h),a.onUploadCallback();let m;if(u instanceof Float32Array)m=i.FLOAT;else if(u instanceof Uint16Array)a.isFloat16BufferAttribute?m=i.HALF_FLOAT:m=i.UNSIGNED_SHORT;else if(u instanceof Int16Array)m=i.SHORT;else if(u instanceof Uint32Array)m=i.UNSIGNED_INT;else if(u instanceof Int32Array)m=i.INT;else if(u instanceof Int8Array)m=i.BYTE;else if(u instanceof Uint8Array)m=i.UNSIGNED_BYTE;else if(u instanceof Uint8ClampedArray)m=i.UNSIGNED_BYTE;else throw new Error("THREE.WebGLAttributes: Unsupported buffer data format: "+u);return{buffer:d,type:m,bytesPerElement:u.BYTES_PER_ELEMENT,version:a.version,size:f}}function n(a,l,u){const h=l.array,f=l.updateRanges;if(i.bindBuffer(u,a),f.length===0)i.bufferSubData(u,0,h);else{f.sort((m,g)=>m.start-g.start);let d=0;for(let m=1;m<f.length;m++){const g=f[d],M=f[m];M.start<=g.start+g.count+1?g.count=Math.max(g.count,M.start+M.count-g.start):(++d,f[d]=M)}f.length=d+1;for(let m=0,g=f.length;m<g;m++){const M=f[m];i.bufferSubData(u,M.start*h.BYTES_PER_ELEMENT,h,M.start,M.count)}l.clearUpdateRanges()}l.onUploadCallback()}function r(a){return a.isInterleavedBufferAttribute&&(a=a.data),e.get(a)}function s(a){a.isInterleavedBufferAttribute&&(a=a.data);const l=e.get(a);l&&(i.deleteBuffer(l.buffer),e.delete(a))}function o(a,l){if(a.isInterleavedBufferAttribute&&(a=a.data),a.isGLBufferAttribute){const h=e.get(a);(!h||h.version<a.version)&&e.set(a,{buffer:a.buffer,type:a.type,bytesPerElement:a.elementSize,version:a.version});return}const u=e.get(a);if(u===void 0)e.set(a,t(a,l));else if(u.version<a.version){if(u.size!==a.array.byteLength)throw new Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");n(u.buffer,a,l),u.version=a.version}}return{get:r,remove:s,update:o}}class Ei extends kt{constructor(e=1,t=1,n=1,r=1){super(),this.type="PlaneGeometry",this.parameters={width:e,height:t,widthSegments:n,heightSegments:r};const s=e/2,o=t/2,a=Math.floor(n),l=Math.floor(r),u=a+1,h=l+1,f=e/a,d=t/l,m=[],g=[],M=[],p=[];for(let c=0;c<h;c++){const b=c*d-o;for(let y=0;y<u;y++){const E=y*f-s;g.push(E,-b,0),M.push(0,0,1),p.push(y/a),p.push(1-c/l)}}for(let c=0;c<l;c++)for(let b=0;b<a;b++){const y=b+u*c,E=b+u*(c+1),I=b+1+u*(c+1),R=b+1+u*c;m.push(y,E,R),m.push(E,I,R)}this.setIndex(m),this.setAttribute("position",new B0(g,3)),this.setAttribute("normal",new B0(M,3)),this.setAttribute("uv",new B0(p,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Ei(e.width,e.height,e.widthSegments,e.heightSegments)}}var Al=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,wl=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,Rl=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,Cl=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,Pl=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,Ll=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,Dl=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	reflectedLight.indirectDiffuse *= ambientOcclusion;
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		reflectedLight.indirectSpecular *= computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
	#endif
#endif`,Ul=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,Il=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec3 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 ).rgb;
	}
#endif`,Nl=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,Fl=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,Ol=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,Bl=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,zl=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,Hl=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,Gl=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,Vl=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,kl=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,Wl=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,Xl=`#if defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#elif defined( USE_COLOR )
	diffuseColor.rgb *= vColor;
#endif`,ql=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR )
	varying vec3 vColor;
#endif`,Yl=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec3 vColor;
#endif`,$l=`#if defined( USE_COLOR_ALPHA )
	vColor = vec4( 1.0 );
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec3( 1.0 );
#endif
#ifdef USE_COLOR
	vColor *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.xyz *= instanceColor.xyz;
#endif
#ifdef USE_BATCHING_COLOR
	vec3 batchingColor = getBatchingColor( getIndirectIndex( gl_DrawID ) );
	vColor.xyz *= batchingColor.xyz;
#endif`,Kl=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
vec3 inverseTransformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( vec4( dir, 0.0 ) * matrix ).xyz );
}
mat3 transposeMat3( const in mat3 m ) {
	mat3 tmp;
	tmp[ 0 ] = vec3( m[ 0 ].x, m[ 1 ].x, m[ 2 ].x );
	tmp[ 1 ] = vec3( m[ 0 ].y, m[ 1 ].y, m[ 2 ].y );
	tmp[ 2 ] = vec3( m[ 0 ].z, m[ 1 ].z, m[ 2 ].z );
	return tmp;
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,Zl=`#ifdef ENVMAP_TYPE_CUBE_UV
	#define cubeUV_minMipLevel 4.0
	#define cubeUV_minTileSize 16.0
	float getFace( vec3 direction ) {
		vec3 absDirection = abs( direction );
		float face = - 1.0;
		if ( absDirection.x > absDirection.z ) {
			if ( absDirection.x > absDirection.y )
				face = direction.x > 0.0 ? 0.0 : 3.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		} else {
			if ( absDirection.z > absDirection.y )
				face = direction.z > 0.0 ? 2.0 : 5.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		}
		return face;
	}
	vec2 getUV( vec3 direction, float face ) {
		vec2 uv;
		if ( face == 0.0 ) {
			uv = vec2( direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 1.0 ) {
			uv = vec2( - direction.x, - direction.z ) / abs( direction.y );
		} else if ( face == 2.0 ) {
			uv = vec2( - direction.x, direction.y ) / abs( direction.z );
		} else if ( face == 3.0 ) {
			uv = vec2( - direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 4.0 ) {
			uv = vec2( - direction.x, direction.z ) / abs( direction.y );
		} else {
			uv = vec2( direction.x, direction.y ) / abs( direction.z );
		}
		return 0.5 * ( uv + 1.0 );
	}
	vec3 bilinearCubeUV( sampler2D envMap, vec3 direction, float mipInt ) {
		float face = getFace( direction );
		float filterInt = max( cubeUV_minMipLevel - mipInt, 0.0 );
		mipInt = max( mipInt, cubeUV_minMipLevel );
		float faceSize = exp2( mipInt );
		highp vec2 uv = getUV( direction, face ) * ( faceSize - 2.0 ) + 1.0;
		if ( face > 2.0 ) {
			uv.y += faceSize;
			face -= 3.0;
		}
		uv.x += face * faceSize;
		uv.x += filterInt * 3.0 * cubeUV_minTileSize;
		uv.y += 4.0 * ( exp2( CUBEUV_MAX_MIP ) - faceSize );
		uv.x *= CUBEUV_TEXEL_WIDTH;
		uv.y *= CUBEUV_TEXEL_HEIGHT;
		#ifdef texture2DGradEXT
			return texture2DGradEXT( envMap, uv, vec2( 0.0 ), vec2( 0.0 ) ).rgb;
		#else
			return texture2D( envMap, uv ).rgb;
		#endif
	}
	#define cubeUV_r0 1.0
	#define cubeUV_m0 - 2.0
	#define cubeUV_r1 0.8
	#define cubeUV_m1 - 1.0
	#define cubeUV_r4 0.4
	#define cubeUV_m4 2.0
	#define cubeUV_r5 0.305
	#define cubeUV_m5 3.0
	#define cubeUV_r6 0.21
	#define cubeUV_m6 4.0
	float roughnessToMip( float roughness ) {
		float mip = 0.0;
		if ( roughness >= cubeUV_r1 ) {
			mip = ( cubeUV_r0 - roughness ) * ( cubeUV_m1 - cubeUV_m0 ) / ( cubeUV_r0 - cubeUV_r1 ) + cubeUV_m0;
		} else if ( roughness >= cubeUV_r4 ) {
			mip = ( cubeUV_r1 - roughness ) * ( cubeUV_m4 - cubeUV_m1 ) / ( cubeUV_r1 - cubeUV_r4 ) + cubeUV_m1;
		} else if ( roughness >= cubeUV_r5 ) {
			mip = ( cubeUV_r4 - roughness ) * ( cubeUV_m5 - cubeUV_m4 ) / ( cubeUV_r4 - cubeUV_r5 ) + cubeUV_m4;
		} else if ( roughness >= cubeUV_r6 ) {
			mip = ( cubeUV_r5 - roughness ) * ( cubeUV_m6 - cubeUV_m5 ) / ( cubeUV_r5 - cubeUV_r6 ) + cubeUV_m5;
		} else {
			mip = - 2.0 * log2( 1.16 * roughness );		}
		return mip;
	}
	vec4 textureCubeUV( sampler2D envMap, vec3 sampleDir, float roughness ) {
		float mip = clamp( roughnessToMip( roughness ), cubeUV_m0, CUBEUV_MAX_MIP );
		float mipF = fract( mip );
		float mipInt = floor( mip );
		vec3 color0 = bilinearCubeUV( envMap, sampleDir, mipInt );
		if ( mipF == 0.0 ) {
			return vec4( color0, 1.0 );
		} else {
			vec3 color1 = bilinearCubeUV( envMap, sampleDir, mipInt + 1.0 );
			return vec4( mix( color0, color1, mipF ), 1.0 );
		}
	}
#endif`,jl=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
	#ifdef FLIP_SIDED
		transformedTangent = - transformedTangent;
	#endif
#endif`,Jl=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,Ql=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,ec=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,tc=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,nc="gl_FragColor = linearToOutputTexel( gl_FragColor );",ic=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,rc=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * vec3( flipEnvMap * reflectVec.x, reflectVec.yz ) );
	#else
		vec4 envColor = vec4( 0.0 );
	#endif
	#ifdef ENVMAP_BLENDING_MULTIPLY
		outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_MIX )
		outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_ADD )
		outgoingLight += envColor.xyz * specularStrength * reflectivity;
	#endif
#endif`,sc=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform float flipEnvMap;
	uniform mat3 envMapRotation;
	#ifdef ENVMAP_TYPE_CUBE
		uniform samplerCube envMap;
	#else
		uniform sampler2D envMap;
	#endif
	
#endif`,ac=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,oc=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,lc=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,cc=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,uc=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,hc=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,dc=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,fc=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( texture2D( gradientMap, coord ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,pc=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,mc=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,gc=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,_c=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
#if defined( USE_LIGHT_PROBES )
	uniform vec3 lightProbe[ 9 ];
#endif
vec3 shGetIrradianceAt( in vec3 normal, in vec3 shCoefficients[ 9 ] ) {
	float x = normal.x, y = normal.y, z = normal.z;
	vec3 result = shCoefficients[ 0 ] * 0.886227;
	result += shCoefficients[ 1 ] * 2.0 * 0.511664 * y;
	result += shCoefficients[ 2 ] * 2.0 * 0.511664 * z;
	result += shCoefficients[ 3 ] * 2.0 * 0.511664 * x;
	result += shCoefficients[ 4 ] * 2.0 * 0.429043 * x * y;
	result += shCoefficients[ 5 ] * 2.0 * 0.429043 * y * z;
	result += shCoefficients[ 6 ] * ( 0.743125 * z * z - 0.247708 );
	result += shCoefficients[ 7 ] * 2.0 * 0.429043 * x * z;
	result += shCoefficients[ 8 ] * 0.429043 * ( x * x - y * y );
	return result;
}
vec3 getLightProbeIrradiance( const in vec3 lightProbe[ 9 ], const in vec3 normal ) {
	vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
	vec3 irradiance = shGetIrradianceAt( worldNormal, lightProbe );
	return irradiance;
}
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
#endif`,vc=`#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * worldNormal, 1.0 );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, roughness * roughness) );
			reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_CUBE_UV
				vec3 bentNormal = cross( bitangent, viewDir );
				bentNormal = normalize( cross( bentNormal, bitangent ) );
				bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
				return getIBLRadiance( viewDir, bentNormal, roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
#endif`,xc=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,Mc=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,Sc=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,Ec=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,yc=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb * ( 1.0 - metalnessFactor );
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.0525 );material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = mix( min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = mix( vec3( 0.04 ), diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.0525 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.07, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,bc=`struct PhysicalMaterial {
	vec3 diffuseColor;
	float roughness;
	vec3 specularColor;
	float specularF90;
	float dispersion;
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		float v = 0.5 / ( gv + gl );
		return saturate(v);
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = material.clearcoatRoughness;
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColor;
	float f90 = material.specularF90;
	float roughness = material.roughness;
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float V = V_GGX_SmithCorrelated_Anisotropic( material.alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( material.alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transposeMat3( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float a = roughness < 0.25 ? -339.2 * r2 + 161.4 * roughness - 25.9 : -8.48 * r2 + 14.3 * roughness - 9.95;
	float b = roughness < 0.25 ? 44.0 * r2 - 23.7 * roughness + 3.26 : 1.97 * r2 - 3.27 * roughness + 0.72;
	float DG = exp( a * dotNV + b ) + ( roughness < 0.25 ? 0.0 : 0.1 * ( roughness - 0.25 ) );
	return saturate( DG * RECIPROCAL_PI );
}
vec2 DFGApprox( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	const vec4 c0 = vec4( - 1, - 0.0275, - 0.572, 0.022 );
	const vec4 c1 = vec4( 1, 0.0425, 1.04, - 0.04 );
	vec4 r = roughness * c0 + c1;
	float a004 = min( r.x * r.x, exp2( - 9.28 * dotNV ) ) * r.x + r.y;
	vec2 fab = vec2( - 1.04, 1.04 ) * a004 + r.zw;
	return fab;
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = texture2D( ltc_1, uv );
		vec4 t2 = texture2D( ltc_2, uv );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColor * t2.x + ( vec3( 1.0 ) - material.specularColor ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseColor * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
	#endif
	reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 irradiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularIndirect += irradiance * material.sheenColor * IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
	#endif
	vec3 singleScattering = vec3( 0.0 );
	vec3 multiScattering = vec3( 0.0 );
	vec3 cosineWeightedIrradiance = irradiance * RECIPROCAL_PI;
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.iridescence, material.iridescenceFresnel, material.roughness, singleScattering, multiScattering );
	#else
		computeMultiscattering( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness, singleScattering, multiScattering );
	#endif
	vec3 totalScattering = singleScattering + multiScattering;
	vec3 diffuse = material.diffuseColor * ( 1.0 - max( max( totalScattering.r, totalScattering.g ), totalScattering.b ) );
	reflectedLight.indirectSpecular += radiance * singleScattering;
	reflectedLight.indirectSpecular += multiScattering * cosineWeightedIrradiance;
	reflectedLight.indirectDiffuse += diffuse * cosineWeightedIrradiance;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}`,Tc=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		material.iridescenceFresnel = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		material.iridescenceF0 = Schlick_to_F0( material.iridescenceFresnel, 1.0, dotNVi );
	}
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 iblIrradiance = vec3( 0.0 );
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if defined( USE_LIGHT_PROBES )
		irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );
	#endif
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
#endif
#if defined( RE_IndirectSpecular )
	vec3 radiance = vec3( 0.0 );
	vec3 clearcoatRadiance = vec3( 0.0 );
#endif`,Ac=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD ) && defined( ENVMAP_TYPE_CUBE_UV )
		iblIrradiance += getIBLIrradiance( geometryNormal );
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		radiance += getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,wc=`#if defined( RE_IndirectDiffuse )
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,Rc=`#if defined( USE_LOGDEPTHBUF )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,Cc=`#if defined( USE_LOGDEPTHBUF )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,Pc=`#ifdef USE_LOGDEPTHBUF
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,Lc=`#ifdef USE_LOGDEPTHBUF
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,Dc=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,Uc=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,Ic=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,Nc=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,Fc=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,Oc=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,Bc=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,zc=`#if defined( USE_MORPHCOLORS )
	vColor *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,Hc=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,Gc=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,Vc=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,kc=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,Wc=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,Xc=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,qc=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Yc=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
	#endif
#endif`,$c=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,Kc=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,Zc=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,jc=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,Jc=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,Qc=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,eu=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return depth * ( near - far ) - near;
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return ( near * far ) / ( ( far - near ) * depth - far );
}`,tu=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,nu=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,iu=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,ru=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,su=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,au=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,ou=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform sampler2D pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	float texture2DCompare( sampler2D depths, vec2 uv, float compare ) {
		return step( compare, unpackRGBAToDepth( texture2D( depths, uv ) ) );
	}
	vec2 texture2DDistribution( sampler2D shadow, vec2 uv ) {
		return unpackRGBATo2Half( texture2D( shadow, uv ) );
	}
	float VSMShadow (sampler2D shadow, vec2 uv, float compare ){
		float occlusion = 1.0;
		vec2 distribution = texture2DDistribution( shadow, uv );
		float hard_shadow = step( compare , distribution.x );
		if (hard_shadow != 1.0 ) {
			float distance = compare - distribution.x ;
			float variance = max( 0.00000, distribution.y * distribution.y );
			float softness_probability = variance / (variance + distance * distance );			softness_probability = clamp( ( softness_probability - 0.3 ) / ( 0.95 - 0.3 ), 0.0, 1.0 );			occlusion = clamp( max( hard_shadow, softness_probability ), 0.0, 1.0 );
		}
		return occlusion;
	}
	float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
		float shadow = 1.0;
		shadowCoord.xyz /= shadowCoord.w;
		shadowCoord.z += shadowBias;
		bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
		bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
		if ( frustumTest ) {
		#if defined( SHADOWMAP_TYPE_PCF )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx0 = - texelSize.x * shadowRadius;
			float dy0 = - texelSize.y * shadowRadius;
			float dx1 = + texelSize.x * shadowRadius;
			float dy1 = + texelSize.y * shadowRadius;
			float dx2 = dx0 / 2.0;
			float dy2 = dy0 / 2.0;
			float dx3 = dx1 / 2.0;
			float dy3 = dy1 / 2.0;
			shadow = (
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy1 ), shadowCoord.z )
			) * ( 1.0 / 17.0 );
		#elif defined( SHADOWMAP_TYPE_PCF_SOFT )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx = texelSize.x;
			float dy = texelSize.y;
			vec2 uv = shadowCoord.xy;
			vec2 f = fract( uv * shadowMapSize + 0.5 );
			uv -= f * texelSize;
			shadow = (
				texture2DCompare( shadowMap, uv, shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( dx, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( 0.0, dy ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + texelSize, shadowCoord.z ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, 0.0 ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 0.0 ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, dy ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( 0.0, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 0.0, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( texture2DCompare( shadowMap, uv + vec2( dx, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( dx, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( mix( texture2DCompare( shadowMap, uv + vec2( -dx, -dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, -dy ), shadowCoord.z ),
						  f.x ),
					 mix( texture2DCompare( shadowMap, uv + vec2( -dx, 2.0 * dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 2.0 * dy ), shadowCoord.z ),
						  f.x ),
					 f.y )
			) * ( 1.0 / 9.0 );
		#elif defined( SHADOWMAP_TYPE_VSM )
			shadow = VSMShadow( shadowMap, shadowCoord.xy, shadowCoord.z );
		#else
			shadow = texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z );
		#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	vec2 cubeToUV( vec3 v, float texelSizeY ) {
		vec3 absV = abs( v );
		float scaleToCube = 1.0 / max( absV.x, max( absV.y, absV.z ) );
		absV *= scaleToCube;
		v *= scaleToCube * ( 1.0 - 2.0 * texelSizeY );
		vec2 planar = v.xy;
		float almostATexel = 1.5 * texelSizeY;
		float almostOne = 1.0 - almostATexel;
		if ( absV.z >= almostOne ) {
			if ( v.z > 0.0 )
				planar.x = 4.0 - v.x;
		} else if ( absV.x >= almostOne ) {
			float signX = sign( v.x );
			planar.x = v.z * signX + 2.0 * signX;
		} else if ( absV.y >= almostOne ) {
			float signY = sign( v.y );
			planar.x = v.x + 2.0 * signY + 2.0;
			planar.y = v.z * signY - 2.0;
		}
		return vec2( 0.125, 0.25 ) * planar + vec2( 0.375, 0.75 );
	}
	float getPointShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		
		float lightToPositionLength = length( lightToPosition );
		if ( lightToPositionLength - shadowCameraFar <= 0.0 && lightToPositionLength - shadowCameraNear >= 0.0 ) {
			float dp = ( lightToPositionLength - shadowCameraNear ) / ( shadowCameraFar - shadowCameraNear );			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			vec2 texelSize = vec2( 1.0 ) / ( shadowMapSize * vec2( 4.0, 2.0 ) );
			#if defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_PCF_SOFT ) || defined( SHADOWMAP_TYPE_VSM )
				vec2 offset = vec2( - 1, 1 ) * shadowRadius * texelSize.y;
				shadow = (
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxx, texelSize.y ), dp )
				) * ( 1.0 / 9.0 );
			#else
				shadow = texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp );
			#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
#endif`,lu=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,cu=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	vec3 shadowWorldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,uu=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,hu=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,du=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,fu=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,pu=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,mu=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,gu=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,_u=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,vu=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,xu=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = inverseTransformDirection( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseColor, material.specularColor, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,Mu=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
		
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
		
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		
		#else
		
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,Su=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,Eu=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,yu=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,bu=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`;const Tu=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,Au=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,wu=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,Ru=`#ifdef ENVMAP_TYPE_CUBE
	uniform samplerCube envMap;
#elif defined( ENVMAP_TYPE_CUBE_UV )
	uniform sampler2D envMap;
#endif
uniform float flipEnvMap;
uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <cube_uv_reflection_fragment>
void main() {
	#ifdef ENVMAP_TYPE_CUBE
		vec4 texColor = textureCube( envMap, backgroundRotation * vec3( flipEnvMap * vWorldDirection.x, vWorldDirection.yz ) );
	#elif defined( ENVMAP_TYPE_CUBE_UV )
		vec4 texColor = textureCubeUV( envMap, backgroundRotation * vWorldDirection, backgroundBlurriness );
	#else
		vec4 texColor = vec4( 0.0, 0.0, 0.0, 1.0 );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Cu=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,Pu=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Lu=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,Du=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	float fragCoordZ = 0.5 * vHighPrecisionZW[0] / vHighPrecisionZW[1] + 0.5;
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,Uu=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,Iu=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main () {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = packDepthToRGBA( dist );
}`,Nu=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,Fu=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Ou=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,Bu=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,zu=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,Hu=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Gu=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Vu=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,ku=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,Wu=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Xu=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,qu=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <packing>
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( packNormalToRGB( normal ), diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,Yu=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,$u=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Ku=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,Zu=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
		float sheenEnergyComp = 1.0 - 0.157 * max3( material.sheenColor );
		outgoingLight = outgoingLight * sheenEnergyComp + sheenSpecularDirect + sheenSpecularIndirect;
	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,ju=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Ju=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Qu=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,eh=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,th=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,nh=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <packing>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,ih=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,rh=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,De={alphahash_fragment:Al,alphahash_pars_fragment:wl,alphamap_fragment:Rl,alphamap_pars_fragment:Cl,alphatest_fragment:Pl,alphatest_pars_fragment:Ll,aomap_fragment:Dl,aomap_pars_fragment:Ul,batching_pars_vertex:Il,batching_vertex:Nl,begin_vertex:Fl,beginnormal_vertex:Ol,bsdfs:Bl,iridescence_fragment:zl,bumpmap_pars_fragment:Hl,clipping_planes_fragment:Gl,clipping_planes_pars_fragment:Vl,clipping_planes_pars_vertex:kl,clipping_planes_vertex:Wl,color_fragment:Xl,color_pars_fragment:ql,color_pars_vertex:Yl,color_vertex:$l,common:Kl,cube_uv_reflection_fragment:Zl,defaultnormal_vertex:jl,displacementmap_pars_vertex:Jl,displacementmap_vertex:Ql,emissivemap_fragment:ec,emissivemap_pars_fragment:tc,colorspace_fragment:nc,colorspace_pars_fragment:ic,envmap_fragment:rc,envmap_common_pars_fragment:sc,envmap_pars_fragment:ac,envmap_pars_vertex:oc,envmap_physical_pars_fragment:vc,envmap_vertex:lc,fog_vertex:cc,fog_pars_vertex:uc,fog_fragment:hc,fog_pars_fragment:dc,gradientmap_pars_fragment:fc,lightmap_pars_fragment:pc,lights_lambert_fragment:mc,lights_lambert_pars_fragment:gc,lights_pars_begin:_c,lights_toon_fragment:xc,lights_toon_pars_fragment:Mc,lights_phong_fragment:Sc,lights_phong_pars_fragment:Ec,lights_physical_fragment:yc,lights_physical_pars_fragment:bc,lights_fragment_begin:Tc,lights_fragment_maps:Ac,lights_fragment_end:wc,logdepthbuf_fragment:Rc,logdepthbuf_pars_fragment:Cc,logdepthbuf_pars_vertex:Pc,logdepthbuf_vertex:Lc,map_fragment:Dc,map_pars_fragment:Uc,map_particle_fragment:Ic,map_particle_pars_fragment:Nc,metalnessmap_fragment:Fc,metalnessmap_pars_fragment:Oc,morphinstance_vertex:Bc,morphcolor_vertex:zc,morphnormal_vertex:Hc,morphtarget_pars_vertex:Gc,morphtarget_vertex:Vc,normal_fragment_begin:kc,normal_fragment_maps:Wc,normal_pars_fragment:Xc,normal_pars_vertex:qc,normal_vertex:Yc,normalmap_pars_fragment:$c,clearcoat_normal_fragment_begin:Kc,clearcoat_normal_fragment_maps:Zc,clearcoat_pars_fragment:jc,iridescence_pars_fragment:Jc,opaque_fragment:Qc,packing:eu,premultiplied_alpha_fragment:tu,project_vertex:nu,dithering_fragment:iu,dithering_pars_fragment:ru,roughnessmap_fragment:su,roughnessmap_pars_fragment:au,shadowmap_pars_fragment:ou,shadowmap_pars_vertex:lu,shadowmap_vertex:cu,shadowmask_pars_fragment:uu,skinbase_vertex:hu,skinning_pars_vertex:du,skinning_vertex:fu,skinnormal_vertex:pu,specularmap_fragment:mu,specularmap_pars_fragment:gu,tonemapping_fragment:_u,tonemapping_pars_fragment:vu,transmission_fragment:xu,transmission_pars_fragment:Mu,uv_pars_fragment:Su,uv_pars_vertex:Eu,uv_vertex:yu,worldpos_vertex:bu,background_vert:Tu,background_frag:Au,backgroundCube_vert:wu,backgroundCube_frag:Ru,cube_vert:Cu,cube_frag:Pu,depth_vert:Lu,depth_frag:Du,distanceRGBA_vert:Uu,distanceRGBA_frag:Iu,equirect_vert:Nu,equirect_frag:Fu,linedashed_vert:Ou,linedashed_frag:Bu,meshbasic_vert:zu,meshbasic_frag:Hu,meshlambert_vert:Gu,meshlambert_frag:Vu,meshmatcap_vert:ku,meshmatcap_frag:Wu,meshnormal_vert:Xu,meshnormal_frag:qu,meshphong_vert:Yu,meshphong_frag:$u,meshphysical_vert:Ku,meshphysical_frag:Zu,meshtoon_vert:ju,meshtoon_frag:Ju,points_vert:Qu,points_frag:eh,shadow_vert:th,shadow_frag:nh,sprite_vert:ih,sprite_frag:rh},ne={common:{diffuse:{value:new ke(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new Pe},alphaMap:{value:null},alphaMapTransform:{value:new Pe},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new Pe}},envmap:{envMap:{value:null},envMapRotation:{value:new Pe},flipEnvMap:{value:-1},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new Pe}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new Pe}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new Pe},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new Pe},normalScale:{value:new Ke(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new Pe},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new Pe}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new Pe}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new Pe}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new ke(16777215)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMap:{value:[]},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotShadowMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMap:{value:[]},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null}},points:{diffuse:{value:new ke(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new Pe},alphaTest:{value:0},uvTransform:{value:new Pe}},sprite:{diffuse:{value:new ke(16777215)},opacity:{value:1},center:{value:new Ke(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new Pe},alphaMap:{value:null},alphaMapTransform:{value:new Pe},alphaTest:{value:0}}},Gt={basic:{uniforms:ft([ne.common,ne.specularmap,ne.envmap,ne.aomap,ne.lightmap,ne.fog]),vertexShader:De.meshbasic_vert,fragmentShader:De.meshbasic_frag},lambert:{uniforms:ft([ne.common,ne.specularmap,ne.envmap,ne.aomap,ne.lightmap,ne.emissivemap,ne.bumpmap,ne.normalmap,ne.displacementmap,ne.fog,ne.lights,{emissive:{value:new ke(0)}}]),vertexShader:De.meshlambert_vert,fragmentShader:De.meshlambert_frag},phong:{uniforms:ft([ne.common,ne.specularmap,ne.envmap,ne.aomap,ne.lightmap,ne.emissivemap,ne.bumpmap,ne.normalmap,ne.displacementmap,ne.fog,ne.lights,{emissive:{value:new ke(0)},specular:{value:new ke(1118481)},shininess:{value:30}}]),vertexShader:De.meshphong_vert,fragmentShader:De.meshphong_frag},standard:{uniforms:ft([ne.common,ne.envmap,ne.aomap,ne.lightmap,ne.emissivemap,ne.bumpmap,ne.normalmap,ne.displacementmap,ne.roughnessmap,ne.metalnessmap,ne.fog,ne.lights,{emissive:{value:new ke(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:De.meshphysical_vert,fragmentShader:De.meshphysical_frag},toon:{uniforms:ft([ne.common,ne.aomap,ne.lightmap,ne.emissivemap,ne.bumpmap,ne.normalmap,ne.displacementmap,ne.gradientmap,ne.fog,ne.lights,{emissive:{value:new ke(0)}}]),vertexShader:De.meshtoon_vert,fragmentShader:De.meshtoon_frag},matcap:{uniforms:ft([ne.common,ne.bumpmap,ne.normalmap,ne.displacementmap,ne.fog,{matcap:{value:null}}]),vertexShader:De.meshmatcap_vert,fragmentShader:De.meshmatcap_frag},points:{uniforms:ft([ne.points,ne.fog]),vertexShader:De.points_vert,fragmentShader:De.points_frag},dashed:{uniforms:ft([ne.common,ne.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:De.linedashed_vert,fragmentShader:De.linedashed_frag},depth:{uniforms:ft([ne.common,ne.displacementmap]),vertexShader:De.depth_vert,fragmentShader:De.depth_frag},normal:{uniforms:ft([ne.common,ne.bumpmap,ne.normalmap,ne.displacementmap,{opacity:{value:1}}]),vertexShader:De.meshnormal_vert,fragmentShader:De.meshnormal_frag},sprite:{uniforms:ft([ne.sprite,ne.fog]),vertexShader:De.sprite_vert,fragmentShader:De.sprite_frag},background:{uniforms:{uvTransform:{value:new Pe},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:De.background_vert,fragmentShader:De.background_frag},backgroundCube:{uniforms:{envMap:{value:null},flipEnvMap:{value:-1},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new Pe}},vertexShader:De.backgroundCube_vert,fragmentShader:De.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:De.cube_vert,fragmentShader:De.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:De.equirect_vert,fragmentShader:De.equirect_frag},distanceRGBA:{uniforms:ft([ne.common,ne.displacementmap,{referencePosition:{value:new F},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:De.distanceRGBA_vert,fragmentShader:De.distanceRGBA_frag},shadow:{uniforms:ft([ne.lights,ne.fog,{color:{value:new ke(0)},opacity:{value:1}}]),vertexShader:De.shadow_vert,fragmentShader:De.shadow_frag}};Gt.physical={uniforms:ft([Gt.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new Pe},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new Pe},clearcoatNormalScale:{value:new Ke(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new Pe},dispersion:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new Pe},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new Pe},sheen:{value:0},sheenColor:{value:new ke(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new Pe},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new Pe},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new Pe},transmissionSamplerSize:{value:new Ke},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new Pe},attenuationDistance:{value:0},attenuationColor:{value:new ke(0)},specularColor:{value:new ke(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new Pe},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new Pe},anisotropyVector:{value:new Ke},anisotropyMap:{value:null},anisotropyMapTransform:{value:new Pe}}]),vertexShader:De.meshphysical_vert,fragmentShader:De.meshphysical_frag};const ii={r:0,b:0,g:0},R0=new l0,sh=new st;function ah(i,e,t,n,r,s,o){const a=new ke(0);let l=s===!0?0:1,u,h,f=null,d=0,m=null;function g(b){let y=b.isScene===!0?b.background:null;return y&&y.isTexture&&(y=(b.backgroundBlurriness>0?t:e).get(y)),y}function M(b){let y=!1;const E=g(b);E===null?c(a,l):E&&E.isColor&&(c(E,1),y=!0);const I=i.xr.getEnvironmentBlendMode();I==="additive"?n.buffers.color.setClear(0,0,0,1,o):I==="alpha-blend"&&n.buffers.color.setClear(0,0,0,0,o),(i.autoClear||y)&&(n.buffers.depth.setTest(!0),n.buffers.depth.setMask(!0),n.buffers.color.setMask(!0),i.clear(i.autoClearColor,i.autoClearDepth,i.autoClearStencil))}function p(b,y){const E=g(y);E&&(E.isCubeTexture||E.mapping===xi)?(h===void 0&&(h=new r0(new Fn(1,1,1),new Wt({name:"BackgroundCubeMaterial",uniforms:pn(Gt.backgroundCube.uniforms),vertexShader:Gt.backgroundCube.vertexShader,fragmentShader:Gt.backgroundCube.fragmentShader,side:xt,depthTest:!1,depthWrite:!1,fog:!1})),h.geometry.deleteAttribute("normal"),h.geometry.deleteAttribute("uv"),h.onBeforeRender=function(I,R,A){this.matrixWorld.copyPosition(A.matrixWorld)},Object.defineProperty(h.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),r.update(h)),R0.copy(y.backgroundRotation),R0.x*=-1,R0.y*=-1,R0.z*=-1,E.isCubeTexture&&E.isRenderTargetTexture===!1&&(R0.y*=-1,R0.z*=-1),h.material.uniforms.envMap.value=E,h.material.uniforms.flipEnvMap.value=E.isCubeTexture&&E.isRenderTargetTexture===!1?-1:1,h.material.uniforms.backgroundBlurriness.value=y.backgroundBlurriness,h.material.uniforms.backgroundIntensity.value=y.backgroundIntensity,h.material.uniforms.backgroundRotation.value.setFromMatrix4(sh.makeRotationFromEuler(R0)),h.material.toneMapped=He.getTransfer(E.colorSpace)!==Ye,(f!==E||d!==E.version||m!==i.toneMapping)&&(h.material.needsUpdate=!0,f=E,d=E.version,m=i.toneMapping),h.layers.enableAll(),b.unshift(h,h.geometry,h.material,0,0,null)):E&&E.isTexture&&(u===void 0&&(u=new r0(new Ei(2,2),new Wt({name:"BackgroundMaterial",uniforms:pn(Gt.background.uniforms),vertexShader:Gt.background.vertexShader,fragmentShader:Gt.background.fragmentShader,side:E0,depthTest:!1,depthWrite:!1,fog:!1})),u.geometry.deleteAttribute("normal"),Object.defineProperty(u.material,"map",{get:function(){return this.uniforms.t2D.value}}),r.update(u)),u.material.uniforms.t2D.value=E,u.material.uniforms.backgroundIntensity.value=y.backgroundIntensity,u.material.toneMapped=He.getTransfer(E.colorSpace)!==Ye,E.matrixAutoUpdate===!0&&E.updateMatrix(),u.material.uniforms.uvTransform.value.copy(E.matrix),(f!==E||d!==E.version||m!==i.toneMapping)&&(u.material.needsUpdate=!0,f=E,d=E.version,m=i.toneMapping),u.layers.enableAll(),b.unshift(u,u.geometry,u.material,0,0,null))}function c(b,y){b.getRGB(ii,za(i)),n.buffers.color.setClear(ii.r,ii.g,ii.b,y,o)}return{getClearColor:function(){return a},setClearColor:function(b,y=1){a.set(b),l=y,c(a,l)},getClearAlpha:function(){return l},setClearAlpha:function(b){l=b,c(a,l)},render:M,addToRenderList:p}}function oh(i,e){const t=i.getParameter(i.MAX_VERTEX_ATTRIBS),n={},r=d(null);let s=r,o=!1;function a(v,w,H,B,X){let K=!1;const k=f(B,H,w);s!==k&&(s=k,u(s.object)),K=m(v,B,H,X),K&&g(v,B,H,X),X!==null&&e.update(X,i.ELEMENT_ARRAY_BUFFER),(K||o)&&(o=!1,E(v,w,H,B),X!==null&&i.bindBuffer(i.ELEMENT_ARRAY_BUFFER,e.get(X).buffer))}function l(){return i.createVertexArray()}function u(v){return i.bindVertexArray(v)}function h(v){return i.deleteVertexArray(v)}function f(v,w,H){const B=H.wireframe===!0;let X=n[v.id];X===void 0&&(X={},n[v.id]=X);let K=X[w.id];K===void 0&&(K={},X[w.id]=K);let k=K[B];return k===void 0&&(k=d(l()),K[B]=k),k}function d(v){const w=[],H=[],B=[];for(let X=0;X<t;X++)w[X]=0,H[X]=0,B[X]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:w,enabledAttributes:H,attributeDivisors:B,object:v,attributes:{},index:null}}function m(v,w,H,B){const X=s.attributes,K=w.attributes;let k=0;const j=H.getAttributes();for(const V in j)if(j[V].location>=0){const ue=X[V];let Me=K[V];if(Me===void 0&&(V==="instanceMatrix"&&v.instanceMatrix&&(Me=v.instanceMatrix),V==="instanceColor"&&v.instanceColor&&(Me=v.instanceColor)),ue===void 0||ue.attribute!==Me||Me&&ue.data!==Me.data)return!0;k++}return s.attributesNum!==k||s.index!==B}function g(v,w,H,B){const X={},K=w.attributes;let k=0;const j=H.getAttributes();for(const V in j)if(j[V].location>=0){let ue=K[V];ue===void 0&&(V==="instanceMatrix"&&v.instanceMatrix&&(ue=v.instanceMatrix),V==="instanceColor"&&v.instanceColor&&(ue=v.instanceColor));const Me={};Me.attribute=ue,ue&&ue.data&&(Me.data=ue.data),X[V]=Me,k++}s.attributes=X,s.attributesNum=k,s.index=B}function M(){const v=s.newAttributes;for(let w=0,H=v.length;w<H;w++)v[w]=0}function p(v){c(v,0)}function c(v,w){const H=s.newAttributes,B=s.enabledAttributes,X=s.attributeDivisors;H[v]=1,B[v]===0&&(i.enableVertexAttribArray(v),B[v]=1),X[v]!==w&&(i.vertexAttribDivisor(v,w),X[v]=w)}function b(){const v=s.newAttributes,w=s.enabledAttributes;for(let H=0,B=w.length;H<B;H++)w[H]!==v[H]&&(i.disableVertexAttribArray(H),w[H]=0)}function y(v,w,H,B,X,K,k){k===!0?i.vertexAttribIPointer(v,w,H,X,K):i.vertexAttribPointer(v,w,H,B,X,K)}function E(v,w,H,B){M();const X=B.attributes,K=H.getAttributes(),k=w.defaultAttributeValues;for(const j in K){const V=K[j];if(V.location>=0){let re=X[j];if(re===void 0&&(j==="instanceMatrix"&&v.instanceMatrix&&(re=v.instanceMatrix),j==="instanceColor"&&v.instanceColor&&(re=v.instanceColor)),re!==void 0){const ue=re.normalized,Me=re.itemSize,Ue=e.get(re);if(Ue===void 0)continue;const $e=Ue.buffer,q=Ue.type,te=Ue.bytesPerElement,_e=q===i.INT||q===i.UNSIGNED_INT||re.gpuType===Zr;if(re.isInterleavedBufferAttribute){const se=re.data,be=se.stride,we=re.offset;if(se.isInstancedInterleavedBuffer){for(let Ie=0;Ie<V.locationSize;Ie++)c(V.location+Ie,se.meshPerAttribute);v.isInstancedMesh!==!0&&B._maxInstanceCount===void 0&&(B._maxInstanceCount=se.meshPerAttribute*se.count)}else for(let Ie=0;Ie<V.locationSize;Ie++)p(V.location+Ie);i.bindBuffer(i.ARRAY_BUFFER,$e);for(let Ie=0;Ie<V.locationSize;Ie++)y(V.location+Ie,Me/V.locationSize,q,ue,be*te,(we+Me/V.locationSize*Ie)*te,_e)}else{if(re.isInstancedBufferAttribute){for(let se=0;se<V.locationSize;se++)c(V.location+se,re.meshPerAttribute);v.isInstancedMesh!==!0&&B._maxInstanceCount===void 0&&(B._maxInstanceCount=re.meshPerAttribute*re.count)}else for(let se=0;se<V.locationSize;se++)p(V.location+se);i.bindBuffer(i.ARRAY_BUFFER,$e);for(let se=0;se<V.locationSize;se++)y(V.location+se,Me/V.locationSize,q,ue,Me*te,Me/V.locationSize*se*te,_e)}}else if(k!==void 0){const ue=k[j];if(ue!==void 0)switch(ue.length){case 2:i.vertexAttrib2fv(V.location,ue);break;case 3:i.vertexAttrib3fv(V.location,ue);break;case 4:i.vertexAttrib4fv(V.location,ue);break;default:i.vertexAttrib1fv(V.location,ue)}}}}b()}function I(){C();for(const v in n){const w=n[v];for(const H in w){const B=w[H];for(const X in B)h(B[X].object),delete B[X];delete w[H]}delete n[v]}}function R(v){if(n[v.id]===void 0)return;const w=n[v.id];for(const H in w){const B=w[H];for(const X in B)h(B[X].object),delete B[X];delete w[H]}delete n[v.id]}function A(v){for(const w in n){const H=n[w];if(H[v.id]===void 0)continue;const B=H[v.id];for(const X in B)h(B[X].object),delete B[X];delete H[v.id]}}function C(){x(),o=!0,s!==r&&(s=r,u(s.object))}function x(){r.geometry=null,r.program=null,r.wireframe=!1}return{setup:a,reset:C,resetDefaultState:x,dispose:I,releaseStatesOfGeometry:R,releaseStatesOfProgram:A,initAttributes:M,enableAttribute:p,disableUnusedAttributes:b}}function lh(i,e,t){let n;function r(u){n=u}function s(u,h){i.drawArrays(n,u,h),t.update(h,n,1)}function o(u,h,f){f!==0&&(i.drawArraysInstanced(n,u,h,f),t.update(h,n,f))}function a(u,h,f){if(f===0)return;e.get("WEBGL_multi_draw").multiDrawArraysWEBGL(n,u,0,h,0,f);let m=0;for(let g=0;g<f;g++)m+=h[g];t.update(m,n,1)}function l(u,h,f,d){if(f===0)return;const m=e.get("WEBGL_multi_draw");if(m===null)for(let g=0;g<u.length;g++)o(u[g],h[g],d[g]);else{m.multiDrawArraysInstancedWEBGL(n,u,0,h,0,d,0,f);let g=0;for(let M=0;M<f;M++)g+=h[M]*d[M];t.update(g,n,1)}}this.setMode=r,this.render=s,this.renderInstances=o,this.renderMultiDraw=a,this.renderMultiDrawInstances=l}function ch(i,e,t,n){let r;function s(){if(r!==void 0)return r;if(e.has("EXT_texture_filter_anisotropic")===!0){const A=e.get("EXT_texture_filter_anisotropic");r=i.getParameter(A.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else r=0;return r}function o(A){return!(A!==Bt&&n.convert(A)!==i.getParameter(i.IMPLEMENTATION_COLOR_READ_FORMAT))}function a(A){const C=A===Ln&&(e.has("EXT_color_buffer_half_float")||e.has("EXT_color_buffer_float"));return!(A!==o0&&n.convert(A)!==i.getParameter(i.IMPLEMENTATION_COLOR_READ_TYPE)&&A!==n0&&!C)}function l(A){if(A==="highp"){if(i.getShaderPrecisionFormat(i.VERTEX_SHADER,i.HIGH_FLOAT).precision>0&&i.getShaderPrecisionFormat(i.FRAGMENT_SHADER,i.HIGH_FLOAT).precision>0)return"highp";A="mediump"}return A==="mediump"&&i.getShaderPrecisionFormat(i.VERTEX_SHADER,i.MEDIUM_FLOAT).precision>0&&i.getShaderPrecisionFormat(i.FRAGMENT_SHADER,i.MEDIUM_FLOAT).precision>0?"mediump":"lowp"}let u=t.precision!==void 0?t.precision:"highp";const h=l(u);h!==u&&(console.warn("THREE.WebGLRenderer:",u,"not supported, using",h,"instead."),u=h);const f=t.logarithmicDepthBuffer===!0,d=t.reverseDepthBuffer===!0&&e.has("EXT_clip_control"),m=i.getParameter(i.MAX_TEXTURE_IMAGE_UNITS),g=i.getParameter(i.MAX_VERTEX_TEXTURE_IMAGE_UNITS),M=i.getParameter(i.MAX_TEXTURE_SIZE),p=i.getParameter(i.MAX_CUBE_MAP_TEXTURE_SIZE),c=i.getParameter(i.MAX_VERTEX_ATTRIBS),b=i.getParameter(i.MAX_VERTEX_UNIFORM_VECTORS),y=i.getParameter(i.MAX_VARYING_VECTORS),E=i.getParameter(i.MAX_FRAGMENT_UNIFORM_VECTORS),I=g>0,R=i.getParameter(i.MAX_SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:s,getMaxPrecision:l,textureFormatReadable:o,textureTypeReadable:a,precision:u,logarithmicDepthBuffer:f,reverseDepthBuffer:d,maxTextures:m,maxVertexTextures:g,maxTextureSize:M,maxCubemapSize:p,maxAttributes:c,maxVertexUniforms:b,maxVaryings:y,maxFragmentUniforms:E,vertexTextures:I,maxSamples:R}}function uh(i){const e=this;let t=null,n=0,r=!1,s=!1;const o=new P0,a=new Pe,l={value:null,needsUpdate:!1};this.uniform=l,this.numPlanes=0,this.numIntersection=0,this.init=function(f,d){const m=f.length!==0||d||n!==0||r;return r=d,n=f.length,m},this.beginShadows=function(){s=!0,h(null)},this.endShadows=function(){s=!1},this.setGlobalState=function(f,d){t=h(f,d,0)},this.setState=function(f,d,m){const g=f.clippingPlanes,M=f.clipIntersection,p=f.clipShadows,c=i.get(f);if(!r||g===null||g.length===0||s&&!p)s?h(null):u();else{const b=s?0:n,y=b*4;let E=c.clippingState||null;l.value=E,E=h(g,d,y,m);for(let I=0;I!==y;++I)E[I]=t[I];c.clippingState=E,this.numIntersection=M?this.numPlanes:0,this.numPlanes+=b}};function u(){l.value!==t&&(l.value=t,l.needsUpdate=n>0),e.numPlanes=n,e.numIntersection=0}function h(f,d,m,g){const M=f!==null?f.length:0;let p=null;if(M!==0){if(p=l.value,g!==!0||p===null){const c=m+M*4,b=d.matrixWorldInverse;a.getNormalMatrix(b),(p===null||p.length<c)&&(p=new Float32Array(c));for(let y=0,E=m;y!==M;++y,E+=4)o.copy(f[y]).applyMatrix4(b,a),o.normal.toArray(p,E),p[E+3]=o.constant}l.value=p,l.needsUpdate=!0}return e.numPlanes=M,e.numIntersection=0,p}}function hh(i){let e=new WeakMap;function t(o,a){return a===pr?o.mapping=un:a===mr&&(o.mapping=hn),o}function n(o){if(o&&o.isTexture){const a=o.mapping;if(a===pr||a===mr)if(e.has(o)){const l=e.get(o).texture;return t(l,o.mapping)}else{const l=o.image;if(l&&l.height>0){const u=new El(l.height);return u.fromEquirectangularTexture(i,o),e.set(o,u),o.addEventListener("dispose",r),t(u.texture,o.mapping)}else return null}}return o}function r(o){const a=o.target;a.removeEventListener("dispose",r);const l=e.get(a);l!==void 0&&(e.delete(a),l.dispose())}function s(){e=new WeakMap}return{get:n,dispose:s}}class dh extends Ha{constructor(e=-1,t=1,n=1,r=-1,s=.1,o=2e3){super(),this.isOrthographicCamera=!0,this.type="OrthographicCamera",this.zoom=1,this.view=null,this.left=e,this.right=t,this.top=n,this.bottom=r,this.near=s,this.far=o,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.left=e.left,this.right=e.right,this.top=e.top,this.bottom=e.bottom,this.near=e.near,this.far=e.far,this.zoom=e.zoom,this.view=e.view===null?null:Object.assign({},e.view),this}setViewOffset(e,t,n,r,s,o){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=n,this.view.offsetY=r,this.view.width=s,this.view.height=o,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=(this.right-this.left)/(2*this.zoom),t=(this.top-this.bottom)/(2*this.zoom),n=(this.right+this.left)/2,r=(this.top+this.bottom)/2;let s=n-e,o=n+e,a=r+t,l=r-t;if(this.view!==null&&this.view.enabled){const u=(this.right-this.left)/this.view.fullWidth/this.zoom,h=(this.top-this.bottom)/this.view.fullHeight/this.zoom;s+=u*this.view.offsetX,o=s+u*this.view.width,a-=h*this.view.offsetY,l=a-h*this.view.height}this.projectionMatrix.makeOrthographic(s,o,a,l,this.near,this.far,this.coordinateSystem),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const t=super.toJSON(e);return t.object.zoom=this.zoom,t.object.left=this.left,t.object.right=this.right,t.object.top=this.top,t.object.bottom=this.bottom,t.object.near=this.near,t.object.far=this.far,this.view!==null&&(t.object.view=Object.assign({},this.view)),t}}const sn=4,zs=[.125,.215,.35,.446,.526,.582],N0=20,ji=new dh,Hs=new ke;let Ji=null,Qi=0,er=0,tr=!1;const L0=(1+Math.sqrt(5))/2,tn=1/L0,Gs=[new F(-L0,tn,0),new F(L0,tn,0),new F(-tn,0,L0),new F(tn,0,L0),new F(0,L0,-tn),new F(0,L0,tn),new F(-1,1,-1),new F(1,1,-1),new F(-1,1,1),new F(1,1,1)];class Vs{constructor(e){this._renderer=e,this._pingPongRenderTarget=null,this._lodMax=0,this._cubeSize=0,this._lodPlanes=[],this._sizeLods=[],this._sigmas=[],this._blurMaterial=null,this._cubemapMaterial=null,this._equirectMaterial=null,this._compileMaterial(this._blurMaterial)}fromScene(e,t=0,n=.1,r=100){Ji=this._renderer.getRenderTarget(),Qi=this._renderer.getActiveCubeFace(),er=this._renderer.getActiveMipmapLevel(),tr=this._renderer.xr.enabled,this._renderer.xr.enabled=!1,this._setSize(256);const s=this._allocateTargets();return s.depthBuffer=!0,this._sceneToCubeUV(e,n,r,s),t>0&&this._blur(s,0,0,t),this._applyPMREM(s),this._cleanup(s),s}fromEquirectangular(e,t=null){return this._fromTexture(e,t)}fromCubemap(e,t=null){return this._fromTexture(e,t)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=Xs(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=Ws(),this._compileMaterial(this._equirectMaterial))}dispose(){this._dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose()}_setSize(e){this._lodMax=Math.floor(Math.log2(e)),this._cubeSize=Math.pow(2,this._lodMax)}_dispose(){this._blurMaterial!==null&&this._blurMaterial.dispose(),this._pingPongRenderTarget!==null&&this._pingPongRenderTarget.dispose();for(let e=0;e<this._lodPlanes.length;e++)this._lodPlanes[e].dispose()}_cleanup(e){this._renderer.setRenderTarget(Ji,Qi,er),this._renderer.xr.enabled=tr,e.scissorTest=!1,ri(e,0,0,e.width,e.height)}_fromTexture(e,t){e.mapping===un||e.mapping===hn?this._setSize(e.image.length===0?16:e.image[0].width||e.image[0].image.width):this._setSize(e.image.width/4),Ji=this._renderer.getRenderTarget(),Qi=this._renderer.getActiveCubeFace(),er=this._renderer.getActiveMipmapLevel(),tr=this._renderer.xr.enabled,this._renderer.xr.enabled=!1;const n=t||this._allocateTargets();return this._textureToCubeUV(e,n),this._applyPMREM(n),this._cleanup(n),n}_allocateTargets(){const e=3*Math.max(this._cubeSize,112),t=4*this._cubeSize,n={magFilter:Vt,minFilter:Vt,generateMipmaps:!1,type:Ln,format:Bt,colorSpace:mn,depthBuffer:!1},r=ks(e,t,n);if(this._pingPongRenderTarget===null||this._pingPongRenderTarget.width!==e||this._pingPongRenderTarget.height!==t){this._pingPongRenderTarget!==null&&this._dispose(),this._pingPongRenderTarget=ks(e,t,n);const{_lodMax:s}=this;({sizeLods:this._sizeLods,lodPlanes:this._lodPlanes,sigmas:this._sigmas}=fh(s)),this._blurMaterial=ph(s,e,t)}return r}_compileMaterial(e){const t=new r0(this._lodPlanes[0],e);this._renderer.compile(t,ji)}_sceneToCubeUV(e,t,n,r){const a=new Tt(90,1,t,n),l=[1,-1,1,1,1,1],u=[1,1,1,-1,-1,-1],h=this._renderer,f=h.autoClear,d=h.toneMapping;h.getClearColor(Hs),h.toneMapping=S0,h.autoClear=!1;const m=new Fa({name:"PMREM.Background",side:xt,depthWrite:!1,depthTest:!1}),g=new r0(new Fn,m);let M=!1;const p=e.background;p?p.isColor&&(m.color.copy(p),e.background=null,M=!0):(m.color.copy(Hs),M=!0);for(let c=0;c<6;c++){const b=c%3;b===0?(a.up.set(0,l[c],0),a.lookAt(u[c],0,0)):b===1?(a.up.set(0,0,l[c]),a.lookAt(0,u[c],0)):(a.up.set(0,l[c],0),a.lookAt(0,0,u[c]));const y=this._cubeSize;ri(r,b*y,c>2?y:0,y,y),h.setRenderTarget(r),M&&h.render(g,a),h.render(e,a)}g.geometry.dispose(),g.material.dispose(),h.toneMapping=d,h.autoClear=f,e.background=p}_textureToCubeUV(e,t){const n=this._renderer,r=e.mapping===un||e.mapping===hn;r?(this._cubemapMaterial===null&&(this._cubemapMaterial=Xs()),this._cubemapMaterial.uniforms.flipEnvMap.value=e.isRenderTargetTexture===!1?-1:1):this._equirectMaterial===null&&(this._equirectMaterial=Ws());const s=r?this._cubemapMaterial:this._equirectMaterial,o=new r0(this._lodPlanes[0],s),a=s.uniforms;a.envMap.value=e;const l=this._cubeSize;ri(t,0,0,3*l,2*l),n.setRenderTarget(t),n.render(o,ji)}_applyPMREM(e){const t=this._renderer,n=t.autoClear;t.autoClear=!1;const r=this._lodPlanes.length;for(let s=1;s<r;s++){const o=Math.sqrt(this._sigmas[s]*this._sigmas[s]-this._sigmas[s-1]*this._sigmas[s-1]),a=Gs[(r-s-1)%Gs.length];this._blur(e,s-1,s,o,a)}t.autoClear=n}_blur(e,t,n,r,s){const o=this._pingPongRenderTarget;this._halfBlur(e,o,t,n,r,"latitudinal",s),this._halfBlur(o,e,n,n,r,"longitudinal",s)}_halfBlur(e,t,n,r,s,o,a){const l=this._renderer,u=this._blurMaterial;o!=="latitudinal"&&o!=="longitudinal"&&console.error("blur direction must be either latitudinal or longitudinal!");const h=3,f=new r0(this._lodPlanes[r],u),d=u.uniforms,m=this._sizeLods[n]-1,g=isFinite(s)?Math.PI/(2*m):2*Math.PI/(2*N0-1),M=s/g,p=isFinite(s)?1+Math.floor(h*M):N0;p>N0&&console.warn(`sigmaRadians, ${s}, is too large and will clip, as it requested ${p} samples when the maximum is set to ${N0}`);const c=[];let b=0;for(let A=0;A<N0;++A){const C=A/M,x=Math.exp(-C*C/2);c.push(x),A===0?b+=x:A<p&&(b+=2*x)}for(let A=0;A<c.length;A++)c[A]=c[A]/b;d.envMap.value=e.texture,d.samples.value=p,d.weights.value=c,d.latitudinal.value=o==="latitudinal",a&&(d.poleAxis.value=a);const{_lodMax:y}=this;d.dTheta.value=g,d.mipInt.value=y-n;const E=this._sizeLods[r],I=3*E*(r>y-sn?r-y+sn:0),R=4*(this._cubeSize-E);ri(t,I,R,3*E,2*E),l.setRenderTarget(t),l.render(f,ji)}}function fh(i){const e=[],t=[],n=[];let r=i;const s=i-sn+1+zs.length;for(let o=0;o<s;o++){const a=Math.pow(2,r);t.push(a);let l=1/a;o>i-sn?l=zs[o-i+sn-1]:o===0&&(l=0),n.push(l);const u=1/(a-2),h=-u,f=1+u,d=[h,h,f,h,f,f,h,h,f,f,h,f],m=6,g=6,M=3,p=2,c=1,b=new Float32Array(M*g*m),y=new Float32Array(p*g*m),E=new Float32Array(c*g*m);for(let R=0;R<m;R++){const A=R%3*2/3-1,C=R>2?0:-1,x=[A,C,0,A+2/3,C,0,A+2/3,C+1,0,A,C,0,A+2/3,C+1,0,A,C+1,0];b.set(x,M*g*R),y.set(d,p*g*R);const v=[R,R,R,R,R,R];E.set(v,c*g*R)}const I=new kt;I.setAttribute("position",new mt(b,M)),I.setAttribute("uv",new mt(y,p)),I.setAttribute("faceIndex",new mt(E,c)),e.push(I),r>sn&&r--}return{lodPlanes:e,sizeLods:t,sigmas:n}}function ks(i,e,t){const n=new H0(i,e,t);return n.texture.mapping=xi,n.texture.name="PMREM.cubeUv",n.scissorTest=!0,n}function ri(i,e,t,n,r){i.viewport.set(e,t,n,r),i.scissor.set(e,t,n,r)}function ph(i,e,t){const n=new Float32Array(N0),r=new F(0,1,0);return new Wt({name:"SphericalGaussianBlur",defines:{n:N0,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/t,CUBEUV_MAX_MIP:`${i}.0`},uniforms:{envMap:{value:null},samples:{value:1},weights:{value:n},latitudinal:{value:!1},dTheta:{value:0},mipInt:{value:0},poleAxis:{value:r}},vertexShader:ns(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform int samples;
			uniform float weights[ n ];
			uniform bool latitudinal;
			uniform float dTheta;
			uniform float mipInt;
			uniform vec3 poleAxis;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			vec3 getSample( float theta, vec3 axis ) {

				float cosTheta = cos( theta );
				// Rodrigues' axis-angle rotation
				vec3 sampleDirection = vOutputDirection * cosTheta
					+ cross( axis, vOutputDirection ) * sin( theta )
					+ axis * dot( axis, vOutputDirection ) * ( 1.0 - cosTheta );

				return bilinearCubeUV( envMap, sampleDirection, mipInt );

			}

			void main() {

				vec3 axis = latitudinal ? poleAxis : cross( poleAxis, vOutputDirection );

				if ( all( equal( axis, vec3( 0.0 ) ) ) ) {

					axis = vec3( vOutputDirection.z, 0.0, - vOutputDirection.x );

				}

				axis = normalize( axis );

				gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 );
				gl_FragColor.rgb += weights[ 0 ] * getSample( 0.0, axis );

				for ( int i = 1; i < n; i++ ) {

					if ( i >= samples ) {

						break;

					}

					float theta = dTheta * float( i );
					gl_FragColor.rgb += weights[ i ] * getSample( -1.0 * theta, axis );
					gl_FragColor.rgb += weights[ i ] * getSample( theta, axis );

				}

			}
		`,blending:M0,depthTest:!1,depthWrite:!1})}function Ws(){return new Wt({name:"EquirectangularToCubeUV",uniforms:{envMap:{value:null}},vertexShader:ns(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;

			#include <common>

			void main() {

				vec3 outputDirection = normalize( vOutputDirection );
				vec2 uv = equirectUv( outputDirection );

				gl_FragColor = vec4( texture2D ( envMap, uv ).rgb, 1.0 );

			}
		`,blending:M0,depthTest:!1,depthWrite:!1})}function Xs(){return new Wt({name:"CubemapToCubeUV",uniforms:{envMap:{value:null},flipEnvMap:{value:-1}},vertexShader:ns(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			uniform float flipEnvMap;

			varying vec3 vOutputDirection;

			uniform samplerCube envMap;

			void main() {

				gl_FragColor = textureCube( envMap, vec3( flipEnvMap * vOutputDirection.x, vOutputDirection.yz ) );

			}
		`,blending:M0,depthTest:!1,depthWrite:!1})}function ns(){return`

		precision mediump float;
		precision mediump int;

		attribute float faceIndex;

		varying vec3 vOutputDirection;

		// RH coordinate system; PMREM face-indexing convention
		vec3 getDirection( vec2 uv, float face ) {

			uv = 2.0 * uv - 1.0;

			vec3 direction = vec3( uv, 1.0 );

			if ( face == 0.0 ) {

				direction = direction.zyx; // ( 1, v, u ) pos x

			} else if ( face == 1.0 ) {

				direction = direction.xzy;
				direction.xz *= -1.0; // ( -u, 1, -v ) pos y

			} else if ( face == 2.0 ) {

				direction.x *= -1.0; // ( -u, v, 1 ) pos z

			} else if ( face == 3.0 ) {

				direction = direction.zyx;
				direction.xz *= -1.0; // ( -1, v, -u ) neg x

			} else if ( face == 4.0 ) {

				direction = direction.xzy;
				direction.xy *= -1.0; // ( -u, -1, v ) neg y

			} else if ( face == 5.0 ) {

				direction.z *= -1.0; // ( u, v, -1 ) neg z

			}

			return direction;

		}

		void main() {

			vOutputDirection = getDirection( uv, faceIndex );
			gl_Position = vec4( position, 1.0 );

		}
	`}function mh(i){let e=new WeakMap,t=null;function n(a){if(a&&a.isTexture){const l=a.mapping,u=l===pr||l===mr,h=l===un||l===hn;if(u||h){let f=e.get(a);const d=f!==void 0?f.texture.pmremVersion:0;if(a.isRenderTargetTexture&&a.pmremVersion!==d)return t===null&&(t=new Vs(i)),f=u?t.fromEquirectangular(a,f):t.fromCubemap(a,f),f.texture.pmremVersion=a.pmremVersion,e.set(a,f),f.texture;if(f!==void 0)return f.texture;{const m=a.image;return u&&m&&m.height>0||h&&m&&r(m)?(t===null&&(t=new Vs(i)),f=u?t.fromEquirectangular(a):t.fromCubemap(a),f.texture.pmremVersion=a.pmremVersion,e.set(a,f),a.addEventListener("dispose",s),f.texture):null}}}return a}function r(a){let l=0;const u=6;for(let h=0;h<u;h++)a[h]!==void 0&&l++;return l===u}function s(a){const l=a.target;l.removeEventListener("dispose",s);const u=e.get(l);u!==void 0&&(e.delete(l),u.dispose())}function o(){e=new WeakMap,t!==null&&(t.dispose(),t=null)}return{get:n,dispose:o}}function gh(i){const e={};function t(n){if(e[n]!==void 0)return e[n];let r;switch(n){case"WEBGL_depth_texture":r=i.getExtension("WEBGL_depth_texture")||i.getExtension("MOZ_WEBGL_depth_texture")||i.getExtension("WEBKIT_WEBGL_depth_texture");break;case"EXT_texture_filter_anisotropic":r=i.getExtension("EXT_texture_filter_anisotropic")||i.getExtension("MOZ_EXT_texture_filter_anisotropic")||i.getExtension("WEBKIT_EXT_texture_filter_anisotropic");break;case"WEBGL_compressed_texture_s3tc":r=i.getExtension("WEBGL_compressed_texture_s3tc")||i.getExtension("MOZ_WEBGL_compressed_texture_s3tc")||i.getExtension("WEBKIT_WEBGL_compressed_texture_s3tc");break;case"WEBGL_compressed_texture_pvrtc":r=i.getExtension("WEBGL_compressed_texture_pvrtc")||i.getExtension("WEBKIT_WEBGL_compressed_texture_pvrtc");break;default:r=i.getExtension(n)}return e[n]=r,r}return{has:function(n){return t(n)!==null},init:function(){t("EXT_color_buffer_float"),t("WEBGL_clip_cull_distance"),t("OES_texture_float_linear"),t("EXT_color_buffer_half_float"),t("WEBGL_multisampled_render_to_texture"),t("WEBGL_render_shared_exponent")},get:function(n){const r=t(n);return r===null&&wn("THREE.WebGLRenderer: "+n+" extension not supported."),r}}}function _h(i,e,t,n){const r={},s=new WeakMap;function o(f){const d=f.target;d.index!==null&&e.remove(d.index);for(const g in d.attributes)e.remove(d.attributes[g]);for(const g in d.morphAttributes){const M=d.morphAttributes[g];for(let p=0,c=M.length;p<c;p++)e.remove(M[p])}d.removeEventListener("dispose",o),delete r[d.id];const m=s.get(d);m&&(e.remove(m),s.delete(d)),n.releaseStatesOfGeometry(d),d.isInstancedBufferGeometry===!0&&delete d._maxInstanceCount,t.memory.geometries--}function a(f,d){return r[d.id]===!0||(d.addEventListener("dispose",o),r[d.id]=!0,t.memory.geometries++),d}function l(f){const d=f.attributes;for(const g in d)e.update(d[g],i.ARRAY_BUFFER);const m=f.morphAttributes;for(const g in m){const M=m[g];for(let p=0,c=M.length;p<c;p++)e.update(M[p],i.ARRAY_BUFFER)}}function u(f){const d=[],m=f.index,g=f.attributes.position;let M=0;if(m!==null){const b=m.array;M=m.version;for(let y=0,E=b.length;y<E;y+=3){const I=b[y+0],R=b[y+1],A=b[y+2];d.push(I,R,R,A,A,I)}}else if(g!==void 0){const b=g.array;M=g.version;for(let y=0,E=b.length/3-1;y<E;y+=3){const I=y+0,R=y+1,A=y+2;d.push(I,R,R,A,A,I)}}else return;const p=new(Pa(d)?Ba:Oa)(d,1);p.version=M;const c=s.get(f);c&&e.remove(c),s.set(f,p)}function h(f){const d=s.get(f);if(d){const m=f.index;m!==null&&d.version<m.version&&u(f)}else u(f);return s.get(f)}return{get:a,update:l,getWireframeAttribute:h}}function vh(i,e,t){let n;function r(d){n=d}let s,o;function a(d){s=d.type,o=d.bytesPerElement}function l(d,m){i.drawElements(n,m,s,d*o),t.update(m,n,1)}function u(d,m,g){g!==0&&(i.drawElementsInstanced(n,m,s,d*o,g),t.update(m,n,g))}function h(d,m,g){if(g===0)return;e.get("WEBGL_multi_draw").multiDrawElementsWEBGL(n,m,0,s,d,0,g);let p=0;for(let c=0;c<g;c++)p+=m[c];t.update(p,n,1)}function f(d,m,g,M){if(g===0)return;const p=e.get("WEBGL_multi_draw");if(p===null)for(let c=0;c<d.length;c++)u(d[c]/o,m[c],M[c]);else{p.multiDrawElementsInstancedWEBGL(n,m,0,s,d,0,M,0,g);let c=0;for(let b=0;b<g;b++)c+=m[b]*M[b];t.update(c,n,1)}}this.setMode=r,this.setIndex=a,this.render=l,this.renderInstances=u,this.renderMultiDraw=h,this.renderMultiDrawInstances=f}function xh(i){const e={geometries:0,textures:0},t={frame:0,calls:0,triangles:0,points:0,lines:0};function n(s,o,a){switch(t.calls++,o){case i.TRIANGLES:t.triangles+=a*(s/3);break;case i.LINES:t.lines+=a*(s/2);break;case i.LINE_STRIP:t.lines+=a*(s-1);break;case i.LINE_LOOP:t.lines+=a*s;break;case i.POINTS:t.points+=a*s;break;default:console.error("THREE.WebGLInfo: Unknown draw mode:",o);break}}function r(){t.calls=0,t.triangles=0,t.points=0,t.lines=0}return{memory:e,render:t,programs:null,autoReset:!0,reset:r,update:n}}function Mh(i,e,t){const n=new WeakMap,r=new rt;function s(o,a,l){const u=o.morphTargetInfluences,h=a.morphAttributes.position||a.morphAttributes.normal||a.morphAttributes.color,f=h!==void 0?h.length:0;let d=n.get(a);if(d===void 0||d.count!==f){let v=function(){C.dispose(),n.delete(a),a.removeEventListener("dispose",v)};var m=v;d!==void 0&&d.texture.dispose();const g=a.morphAttributes.position!==void 0,M=a.morphAttributes.normal!==void 0,p=a.morphAttributes.color!==void 0,c=a.morphAttributes.position||[],b=a.morphAttributes.normal||[],y=a.morphAttributes.color||[];let E=0;g===!0&&(E=1),M===!0&&(E=2),p===!0&&(E=3);let I=a.attributes.position.count*E,R=1;I>e.maxTextureSize&&(R=Math.ceil(I/e.maxTextureSize),I=e.maxTextureSize);const A=new Float32Array(I*R*4*f),C=new Da(A,I,R,f);C.type=n0,C.needsUpdate=!0;const x=E*4;for(let w=0;w<f;w++){const H=c[w],B=b[w],X=y[w],K=I*R*4*w;for(let k=0;k<H.count;k++){const j=k*x;g===!0&&(r.fromBufferAttribute(H,k),A[K+j+0]=r.x,A[K+j+1]=r.y,A[K+j+2]=r.z,A[K+j+3]=0),M===!0&&(r.fromBufferAttribute(B,k),A[K+j+4]=r.x,A[K+j+5]=r.y,A[K+j+6]=r.z,A[K+j+7]=0),p===!0&&(r.fromBufferAttribute(X,k),A[K+j+8]=r.x,A[K+j+9]=r.y,A[K+j+10]=r.z,A[K+j+11]=X.itemSize===4?r.w:1)}}d={count:f,texture:C,size:new Ke(I,R)},n.set(a,d),a.addEventListener("dispose",v)}if(o.isInstancedMesh===!0&&o.morphTexture!==null)l.getUniforms().setValue(i,"morphTexture",o.morphTexture,t);else{let g=0;for(let p=0;p<u.length;p++)g+=u[p];const M=a.morphTargetsRelative?1:1-g;l.getUniforms().setValue(i,"morphTargetBaseInfluence",M),l.getUniforms().setValue(i,"morphTargetInfluences",u)}l.getUniforms().setValue(i,"morphTargetsTexture",d.texture,t),l.getUniforms().setValue(i,"morphTargetsTextureSize",d.size)}return{update:s}}function Sh(i,e,t,n){let r=new WeakMap;function s(l){const u=n.render.frame,h=l.geometry,f=e.get(l,h);if(r.get(f)!==u&&(e.update(f),r.set(f,u)),l.isInstancedMesh&&(l.hasEventListener("dispose",a)===!1&&l.addEventListener("dispose",a),r.get(l)!==u&&(t.update(l.instanceMatrix,i.ARRAY_BUFFER),l.instanceColor!==null&&t.update(l.instanceColor,i.ARRAY_BUFFER),r.set(l,u))),l.isSkinnedMesh){const d=l.skeleton;r.get(d)!==u&&(d.update(),r.set(d,u))}return f}function o(){r=new WeakMap}function a(l){const u=l.target;u.removeEventListener("dispose",a),t.remove(u.instanceMatrix),u.instanceColor!==null&&t.remove(u.instanceColor)}return{update:s,dispose:o}}class Wa extends Mt{constructor(e,t,n,r,s,o,a,l,u,h=on){if(h!==on&&h!==fn)throw new Error("DepthTexture format must be either THREE.DepthFormat or THREE.DepthStencilFormat");n===void 0&&h===on&&(n=z0),n===void 0&&h===fn&&(n=dn),super(null,r,s,o,a,l,h,n,u),this.isDepthTexture=!0,this.image={width:e,height:t},this.magFilter=a!==void 0?a:zt,this.minFilter=l!==void 0?l:zt,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(e){return super.copy(e),this.compareFunction=e.compareFunction,this}toJSON(e){const t=super.toJSON(e);return this.compareFunction!==null&&(t.compareFunction=this.compareFunction),t}}const Xa=new Mt,qs=new Wa(1,1),qa=new Da,Ya=new al,$a=new Ga,Ys=[],$s=[],Ks=new Float32Array(16),Zs=new Float32Array(9),js=new Float32Array(4);function _n(i,e,t){const n=i[0];if(n<=0||n>0)return i;const r=e*t;let s=Ys[r];if(s===void 0&&(s=new Float32Array(r),Ys[r]=s),e!==0){n.toArray(s,0);for(let o=1,a=0;o!==e;++o)a+=t,i[o].toArray(s,a)}return s}function ot(i,e){if(i.length!==e.length)return!1;for(let t=0,n=i.length;t<n;t++)if(i[t]!==e[t])return!1;return!0}function lt(i,e){for(let t=0,n=e.length;t<n;t++)i[t]=e[t]}function yi(i,e){let t=$s[e];t===void 0&&(t=new Int32Array(e),$s[e]=t);for(let n=0;n!==e;++n)t[n]=i.allocateTextureUnit();return t}function Eh(i,e){const t=this.cache;t[0]!==e&&(i.uniform1f(this.addr,e),t[0]=e)}function yh(i,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(i.uniform2f(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(ot(t,e))return;i.uniform2fv(this.addr,e),lt(t,e)}}function bh(i,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(i.uniform3f(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else if(e.r!==void 0)(t[0]!==e.r||t[1]!==e.g||t[2]!==e.b)&&(i.uniform3f(this.addr,e.r,e.g,e.b),t[0]=e.r,t[1]=e.g,t[2]=e.b);else{if(ot(t,e))return;i.uniform3fv(this.addr,e),lt(t,e)}}function Th(i,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(i.uniform4f(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(ot(t,e))return;i.uniform4fv(this.addr,e),lt(t,e)}}function Ah(i,e){const t=this.cache,n=e.elements;if(n===void 0){if(ot(t,e))return;i.uniformMatrix2fv(this.addr,!1,e),lt(t,e)}else{if(ot(t,n))return;js.set(n),i.uniformMatrix2fv(this.addr,!1,js),lt(t,n)}}function wh(i,e){const t=this.cache,n=e.elements;if(n===void 0){if(ot(t,e))return;i.uniformMatrix3fv(this.addr,!1,e),lt(t,e)}else{if(ot(t,n))return;Zs.set(n),i.uniformMatrix3fv(this.addr,!1,Zs),lt(t,n)}}function Rh(i,e){const t=this.cache,n=e.elements;if(n===void 0){if(ot(t,e))return;i.uniformMatrix4fv(this.addr,!1,e),lt(t,e)}else{if(ot(t,n))return;Ks.set(n),i.uniformMatrix4fv(this.addr,!1,Ks),lt(t,n)}}function Ch(i,e){const t=this.cache;t[0]!==e&&(i.uniform1i(this.addr,e),t[0]=e)}function Ph(i,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(i.uniform2i(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(ot(t,e))return;i.uniform2iv(this.addr,e),lt(t,e)}}function Lh(i,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(i.uniform3i(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else{if(ot(t,e))return;i.uniform3iv(this.addr,e),lt(t,e)}}function Dh(i,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(i.uniform4i(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(ot(t,e))return;i.uniform4iv(this.addr,e),lt(t,e)}}function Uh(i,e){const t=this.cache;t[0]!==e&&(i.uniform1ui(this.addr,e),t[0]=e)}function Ih(i,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(i.uniform2ui(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(ot(t,e))return;i.uniform2uiv(this.addr,e),lt(t,e)}}function Nh(i,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(i.uniform3ui(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else{if(ot(t,e))return;i.uniform3uiv(this.addr,e),lt(t,e)}}function Fh(i,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(i.uniform4ui(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(ot(t,e))return;i.uniform4uiv(this.addr,e),lt(t,e)}}function Oh(i,e,t){const n=this.cache,r=t.allocateTextureUnit();n[0]!==r&&(i.uniform1i(this.addr,r),n[0]=r);let s;this.type===i.SAMPLER_2D_SHADOW?(qs.compareFunction=Ca,s=qs):s=Xa,t.setTexture2D(e||s,r)}function Bh(i,e,t){const n=this.cache,r=t.allocateTextureUnit();n[0]!==r&&(i.uniform1i(this.addr,r),n[0]=r),t.setTexture3D(e||Ya,r)}function zh(i,e,t){const n=this.cache,r=t.allocateTextureUnit();n[0]!==r&&(i.uniform1i(this.addr,r),n[0]=r),t.setTextureCube(e||$a,r)}function Hh(i,e,t){const n=this.cache,r=t.allocateTextureUnit();n[0]!==r&&(i.uniform1i(this.addr,r),n[0]=r),t.setTexture2DArray(e||qa,r)}function Gh(i){switch(i){case 5126:return Eh;case 35664:return yh;case 35665:return bh;case 35666:return Th;case 35674:return Ah;case 35675:return wh;case 35676:return Rh;case 5124:case 35670:return Ch;case 35667:case 35671:return Ph;case 35668:case 35672:return Lh;case 35669:case 35673:return Dh;case 5125:return Uh;case 36294:return Ih;case 36295:return Nh;case 36296:return Fh;case 35678:case 36198:case 36298:case 36306:case 35682:return Oh;case 35679:case 36299:case 36307:return Bh;case 35680:case 36300:case 36308:case 36293:return zh;case 36289:case 36303:case 36311:case 36292:return Hh}}function Vh(i,e){i.uniform1fv(this.addr,e)}function kh(i,e){const t=_n(e,this.size,2);i.uniform2fv(this.addr,t)}function Wh(i,e){const t=_n(e,this.size,3);i.uniform3fv(this.addr,t)}function Xh(i,e){const t=_n(e,this.size,4);i.uniform4fv(this.addr,t)}function qh(i,e){const t=_n(e,this.size,4);i.uniformMatrix2fv(this.addr,!1,t)}function Yh(i,e){const t=_n(e,this.size,9);i.uniformMatrix3fv(this.addr,!1,t)}function $h(i,e){const t=_n(e,this.size,16);i.uniformMatrix4fv(this.addr,!1,t)}function Kh(i,e){i.uniform1iv(this.addr,e)}function Zh(i,e){i.uniform2iv(this.addr,e)}function jh(i,e){i.uniform3iv(this.addr,e)}function Jh(i,e){i.uniform4iv(this.addr,e)}function Qh(i,e){i.uniform1uiv(this.addr,e)}function ed(i,e){i.uniform2uiv(this.addr,e)}function td(i,e){i.uniform3uiv(this.addr,e)}function nd(i,e){i.uniform4uiv(this.addr,e)}function id(i,e,t){const n=this.cache,r=e.length,s=yi(t,r);ot(n,s)||(i.uniform1iv(this.addr,s),lt(n,s));for(let o=0;o!==r;++o)t.setTexture2D(e[o]||Xa,s[o])}function rd(i,e,t){const n=this.cache,r=e.length,s=yi(t,r);ot(n,s)||(i.uniform1iv(this.addr,s),lt(n,s));for(let o=0;o!==r;++o)t.setTexture3D(e[o]||Ya,s[o])}function sd(i,e,t){const n=this.cache,r=e.length,s=yi(t,r);ot(n,s)||(i.uniform1iv(this.addr,s),lt(n,s));for(let o=0;o!==r;++o)t.setTextureCube(e[o]||$a,s[o])}function ad(i,e,t){const n=this.cache,r=e.length,s=yi(t,r);ot(n,s)||(i.uniform1iv(this.addr,s),lt(n,s));for(let o=0;o!==r;++o)t.setTexture2DArray(e[o]||qa,s[o])}function od(i){switch(i){case 5126:return Vh;case 35664:return kh;case 35665:return Wh;case 35666:return Xh;case 35674:return qh;case 35675:return Yh;case 35676:return $h;case 5124:case 35670:return Kh;case 35667:case 35671:return Zh;case 35668:case 35672:return jh;case 35669:case 35673:return Jh;case 5125:return Qh;case 36294:return ed;case 36295:return td;case 36296:return nd;case 35678:case 36198:case 36298:case 36306:case 35682:return id;case 35679:case 36299:case 36307:return rd;case 35680:case 36300:case 36308:case 36293:return sd;case 36289:case 36303:case 36311:case 36292:return ad}}class ld{constructor(e,t,n){this.id=e,this.addr=n,this.cache=[],this.type=t.type,this.setValue=Gh(t.type)}}class cd{constructor(e,t,n){this.id=e,this.addr=n,this.cache=[],this.type=t.type,this.size=t.size,this.setValue=od(t.type)}}class ud{constructor(e){this.id=e,this.seq=[],this.map={}}setValue(e,t,n){const r=this.seq;for(let s=0,o=r.length;s!==o;++s){const a=r[s];a.setValue(e,t[a.id],n)}}}const nr=/(\w+)(\])?(\[|\.)?/g;function Js(i,e){i.seq.push(e),i.map[e.id]=e}function hd(i,e,t){const n=i.name,r=n.length;for(nr.lastIndex=0;;){const s=nr.exec(n),o=nr.lastIndex;let a=s[1];const l=s[2]==="]",u=s[3];if(l&&(a=a|0),u===void 0||u==="["&&o+2===r){Js(t,u===void 0?new ld(a,i,e):new cd(a,i,e));break}else{let f=t.map[a];f===void 0&&(f=new ud(a),Js(t,f)),t=f}}}class fi{constructor(e,t){this.seq=[],this.map={};const n=e.getProgramParameter(t,e.ACTIVE_UNIFORMS);for(let r=0;r<n;++r){const s=e.getActiveUniform(t,r),o=e.getUniformLocation(t,s.name);hd(s,o,this)}}setValue(e,t,n,r){const s=this.map[t];s!==void 0&&s.setValue(e,n,r)}setOptional(e,t,n){const r=t[n];r!==void 0&&this.setValue(e,n,r)}static upload(e,t,n,r){for(let s=0,o=t.length;s!==o;++s){const a=t[s],l=n[a.id];l.needsUpdate!==!1&&a.setValue(e,l.value,r)}}static seqWithValue(e,t){const n=[];for(let r=0,s=e.length;r!==s;++r){const o=e[r];o.id in t&&n.push(o)}return n}}function Qs(i,e,t){const n=i.createShader(e);return i.shaderSource(n,t),i.compileShader(n),n}const dd=37297;let fd=0;function pd(i,e){const t=i.split(`
`),n=[],r=Math.max(e-6,0),s=Math.min(e+6,t.length);for(let o=r;o<s;o++){const a=o+1;n.push(`${a===e?">":" "} ${a}: ${t[o]}`)}return n.join(`
`)}const ea=new Pe;function md(i){He._getMatrix(ea,He.workingColorSpace,i);const e=`mat3( ${ea.elements.map(t=>t.toFixed(4))} )`;switch(He.getTransfer(i)){case Mi:return[e,"LinearTransferOETF"];case Ye:return[e,"sRGBTransferOETF"];default:return console.warn("THREE.WebGLProgram: Unsupported color space: ",i),[e,"LinearTransferOETF"]}}function ta(i,e,t){const n=i.getShaderParameter(e,i.COMPILE_STATUS),r=i.getShaderInfoLog(e).trim();if(n&&r==="")return"";const s=/ERROR: 0:(\d+)/.exec(r);if(s){const o=parseInt(s[1]);return t.toUpperCase()+`

`+r+`

`+pd(i.getShaderSource(e),o)}else return r}function gd(i,e){const t=md(e);return[`vec4 ${i}( vec4 value ) {`,`	return ${t[1]}( vec4( value.rgb * ${t[0]}, value.a ) );`,"}"].join(`
`)}function _d(i,e){let t;switch(e){case Do:t="Linear";break;case Uo:t="Reinhard";break;case Io:t="Cineon";break;case No:t="ACESFilmic";break;case Oo:t="AgX";break;case Bo:t="Neutral";break;case Fo:t="Custom";break;default:console.warn("THREE.WebGLProgram: Unsupported toneMapping:",e),t="Linear"}return"vec3 "+i+"( vec3 color ) { return "+t+"ToneMapping( color ); }"}const si=new F;function vd(){He.getLuminanceCoefficients(si);const i=si.x.toFixed(4),e=si.y.toFixed(4),t=si.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${i}, ${e}, ${t} );`,"	return dot( weights, rgb );","}"].join(`
`)}function xd(i){return[i.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",i.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(Rn).join(`
`)}function Md(i){const e=[];for(const t in i){const n=i[t];n!==!1&&e.push("#define "+t+" "+n)}return e.join(`
`)}function Sd(i,e){const t={},n=i.getProgramParameter(e,i.ACTIVE_ATTRIBUTES);for(let r=0;r<n;r++){const s=i.getActiveAttrib(e,r),o=s.name;let a=1;s.type===i.FLOAT_MAT2&&(a=2),s.type===i.FLOAT_MAT3&&(a=3),s.type===i.FLOAT_MAT4&&(a=4),t[o]={type:s.type,location:i.getAttribLocation(e,o),locationSize:a}}return t}function Rn(i){return i!==""}function na(i,e){const t=e.numSpotLightShadows+e.numSpotLightMaps-e.numSpotLightShadowsWithMaps;return i.replace(/NUM_DIR_LIGHTS/g,e.numDirLights).replace(/NUM_SPOT_LIGHTS/g,e.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,e.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,t).replace(/NUM_RECT_AREA_LIGHTS/g,e.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,e.numPointLights).replace(/NUM_HEMI_LIGHTS/g,e.numHemiLights).replace(/NUM_DIR_LIGHT_SHADOWS/g,e.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,e.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,e.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,e.numPointLightShadows)}function ia(i,e){return i.replace(/NUM_CLIPPING_PLANES/g,e.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,e.numClippingPlanes-e.numClipIntersection)}const Ed=/^[ \t]*#include +<([\w\d./]+)>/gm;function Xr(i){return i.replace(Ed,bd)}const yd=new Map;function bd(i,e){let t=De[e];if(t===void 0){const n=yd.get(e);if(n!==void 0)t=De[n],console.warn('THREE.WebGLRenderer: Shader chunk "%s" has been deprecated. Use "%s" instead.',e,n);else throw new Error("Can not resolve #include <"+e+">")}return Xr(t)}const Td=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function ra(i){return i.replace(Td,Ad)}function Ad(i,e,t,n){let r="";for(let s=parseInt(e);s<parseInt(t);s++)r+=n.replace(/\[\s*i\s*\]/g,"[ "+s+" ]").replace(/UNROLLED_LOOP_INDEX/g,s);return r}function sa(i){let e=`precision ${i.precision} float;
	precision ${i.precision} int;
	precision ${i.precision} sampler2D;
	precision ${i.precision} samplerCube;
	precision ${i.precision} sampler3D;
	precision ${i.precision} sampler2DArray;
	precision ${i.precision} sampler2DShadow;
	precision ${i.precision} samplerCubeShadow;
	precision ${i.precision} sampler2DArrayShadow;
	precision ${i.precision} isampler2D;
	precision ${i.precision} isampler3D;
	precision ${i.precision} isamplerCube;
	precision ${i.precision} isampler2DArray;
	precision ${i.precision} usampler2D;
	precision ${i.precision} usampler3D;
	precision ${i.precision} usamplerCube;
	precision ${i.precision} usampler2DArray;
	`;return i.precision==="highp"?e+=`
#define HIGH_PRECISION`:i.precision==="mediump"?e+=`
#define MEDIUM_PRECISION`:i.precision==="lowp"&&(e+=`
#define LOW_PRECISION`),e}function wd(i){let e="SHADOWMAP_TYPE_BASIC";return i.shadowMapType===ga?e="SHADOWMAP_TYPE_PCF":i.shadowMapType===uo?e="SHADOWMAP_TYPE_PCF_SOFT":i.shadowMapType===Qt&&(e="SHADOWMAP_TYPE_VSM"),e}function Rd(i){let e="ENVMAP_TYPE_CUBE";if(i.envMap)switch(i.envMapMode){case un:case hn:e="ENVMAP_TYPE_CUBE";break;case xi:e="ENVMAP_TYPE_CUBE_UV";break}return e}function Cd(i){let e="ENVMAP_MODE_REFLECTION";if(i.envMap)switch(i.envMapMode){case hn:e="ENVMAP_MODE_REFRACTION";break}return e}function Pd(i){let e="ENVMAP_BLENDING_NONE";if(i.envMap)switch(i.combine){case _a:e="ENVMAP_BLENDING_MULTIPLY";break;case Po:e="ENVMAP_BLENDING_MIX";break;case Lo:e="ENVMAP_BLENDING_ADD";break}return e}function Ld(i){const e=i.envMapCubeUVHeight;if(e===null)return null;const t=Math.log2(e)-2,n=1/e;return{texelWidth:1/(3*Math.max(Math.pow(2,t),7*16)),texelHeight:n,maxMip:t}}function Dd(i,e,t,n){const r=i.getContext(),s=t.defines;let o=t.vertexShader,a=t.fragmentShader;const l=wd(t),u=Rd(t),h=Cd(t),f=Pd(t),d=Ld(t),m=xd(t),g=Md(s),M=r.createProgram();let p,c,b=t.glslVersion?"#version "+t.glslVersion+`
`:"";t.isRawShaderMaterial?(p=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,g].filter(Rn).join(`
`),p.length>0&&(p+=`
`),c=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,g].filter(Rn).join(`
`),c.length>0&&(c+=`
`)):(p=[sa(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,g,t.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",t.batching?"#define USE_BATCHING":"",t.batchingColor?"#define USE_BATCHING_COLOR":"",t.instancing?"#define USE_INSTANCING":"",t.instancingColor?"#define USE_INSTANCING_COLOR":"",t.instancingMorph?"#define USE_INSTANCING_MORPH":"",t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.map?"#define USE_MAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+h:"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.displacementMap?"#define USE_DISPLACEMENTMAP":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.mapUv?"#define MAP_UV "+t.mapUv:"",t.alphaMapUv?"#define ALPHAMAP_UV "+t.alphaMapUv:"",t.lightMapUv?"#define LIGHTMAP_UV "+t.lightMapUv:"",t.aoMapUv?"#define AOMAP_UV "+t.aoMapUv:"",t.emissiveMapUv?"#define EMISSIVEMAP_UV "+t.emissiveMapUv:"",t.bumpMapUv?"#define BUMPMAP_UV "+t.bumpMapUv:"",t.normalMapUv?"#define NORMALMAP_UV "+t.normalMapUv:"",t.displacementMapUv?"#define DISPLACEMENTMAP_UV "+t.displacementMapUv:"",t.metalnessMapUv?"#define METALNESSMAP_UV "+t.metalnessMapUv:"",t.roughnessMapUv?"#define ROUGHNESSMAP_UV "+t.roughnessMapUv:"",t.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+t.anisotropyMapUv:"",t.clearcoatMapUv?"#define CLEARCOATMAP_UV "+t.clearcoatMapUv:"",t.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+t.clearcoatNormalMapUv:"",t.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+t.clearcoatRoughnessMapUv:"",t.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+t.iridescenceMapUv:"",t.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+t.iridescenceThicknessMapUv:"",t.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+t.sheenColorMapUv:"",t.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+t.sheenRoughnessMapUv:"",t.specularMapUv?"#define SPECULARMAP_UV "+t.specularMapUv:"",t.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+t.specularColorMapUv:"",t.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+t.specularIntensityMapUv:"",t.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+t.transmissionMapUv:"",t.thicknessMapUv?"#define THICKNESSMAP_UV "+t.thicknessMapUv:"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexColors?"#define USE_COLOR":"",t.vertexAlphas?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.flatShading?"#define FLAT_SHADED":"",t.skinning?"#define USE_SKINNING":"",t.morphTargets?"#define USE_MORPHTARGETS":"",t.morphNormals&&t.flatShading===!1?"#define USE_MORPHNORMALS":"",t.morphColors?"#define USE_MORPHCOLORS":"",t.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+t.morphTextureStride:"",t.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+t.morphTargetsCount:"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+l:"",t.sizeAttenuation?"#define USE_SIZEATTENUATION":"",t.numLightProbes>0?"#define USE_LIGHT_PROBES":"",t.logarithmicDepthBuffer?"#define USE_LOGDEPTHBUF":"",t.reverseDepthBuffer?"#define USE_REVERSEDEPTHBUF":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","	attribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","	attribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","	uniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","	attribute vec2 uv1;","#endif","#ifdef USE_UV2","	attribute vec2 uv2;","#endif","#ifdef USE_UV3","	attribute vec2 uv3;","#endif","#ifdef USE_TANGENT","	attribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","	attribute vec4 color;","#elif defined( USE_COLOR )","	attribute vec3 color;","#endif","#ifdef USE_SKINNING","	attribute vec4 skinIndex;","	attribute vec4 skinWeight;","#endif",`
`].filter(Rn).join(`
`),c=[sa(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,g,t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",t.map?"#define USE_MAP":"",t.matcap?"#define USE_MATCAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+u:"",t.envMap?"#define "+h:"",t.envMap?"#define "+f:"",d?"#define CUBEUV_TEXEL_WIDTH "+d.texelWidth:"",d?"#define CUBEUV_TEXEL_HEIGHT "+d.texelHeight:"",d?"#define CUBEUV_MAX_MIP "+d.maxMip+".0":"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoat?"#define USE_CLEARCOAT":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.dispersion?"#define USE_DISPERSION":"",t.iridescence?"#define USE_IRIDESCENCE":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaTest?"#define USE_ALPHATEST":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.sheen?"#define USE_SHEEN":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexColors||t.instancingColor||t.batchingColor?"#define USE_COLOR":"",t.vertexAlphas?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.gradientMap?"#define USE_GRADIENTMAP":"",t.flatShading?"#define FLAT_SHADED":"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+l:"",t.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",t.numLightProbes>0?"#define USE_LIGHT_PROBES":"",t.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",t.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",t.logarithmicDepthBuffer?"#define USE_LOGDEPTHBUF":"",t.reverseDepthBuffer?"#define USE_REVERSEDEPTHBUF":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",t.toneMapping!==S0?"#define TONE_MAPPING":"",t.toneMapping!==S0?De.tonemapping_pars_fragment:"",t.toneMapping!==S0?_d("toneMapping",t.toneMapping):"",t.dithering?"#define DITHERING":"",t.opaque?"#define OPAQUE":"",De.colorspace_pars_fragment,gd("linearToOutputTexel",t.outputColorSpace),vd(),t.useDepthPacking?"#define DEPTH_PACKING "+t.depthPacking:"",`
`].filter(Rn).join(`
`)),o=Xr(o),o=na(o,t),o=ia(o,t),a=Xr(a),a=na(a,t),a=ia(a,t),o=ra(o),a=ra(a),t.isRawShaderMaterial!==!0&&(b=`#version 300 es
`,p=[m,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+p,c=["#define varying in",t.glslVersion===vs?"":"layout(location = 0) out highp vec4 pc_fragColor;",t.glslVersion===vs?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+c);const y=b+p+o,E=b+c+a,I=Qs(r,r.VERTEX_SHADER,y),R=Qs(r,r.FRAGMENT_SHADER,E);r.attachShader(M,I),r.attachShader(M,R),t.index0AttributeName!==void 0?r.bindAttribLocation(M,0,t.index0AttributeName):t.morphTargets===!0&&r.bindAttribLocation(M,0,"position"),r.linkProgram(M);function A(w){if(i.debug.checkShaderErrors){const H=r.getProgramInfoLog(M).trim(),B=r.getShaderInfoLog(I).trim(),X=r.getShaderInfoLog(R).trim();let K=!0,k=!0;if(r.getProgramParameter(M,r.LINK_STATUS)===!1)if(K=!1,typeof i.debug.onShaderError=="function")i.debug.onShaderError(r,M,I,R);else{const j=ta(r,I,"vertex"),V=ta(r,R,"fragment");console.error("THREE.WebGLProgram: Shader Error "+r.getError()+" - VALIDATE_STATUS "+r.getProgramParameter(M,r.VALIDATE_STATUS)+`

Material Name: `+w.name+`
Material Type: `+w.type+`

Program Info Log: `+H+`
`+j+`
`+V)}else H!==""?console.warn("THREE.WebGLProgram: Program Info Log:",H):(B===""||X==="")&&(k=!1);k&&(w.diagnostics={runnable:K,programLog:H,vertexShader:{log:B,prefix:p},fragmentShader:{log:X,prefix:c}})}r.deleteShader(I),r.deleteShader(R),C=new fi(r,M),x=Sd(r,M)}let C;this.getUniforms=function(){return C===void 0&&A(this),C};let x;this.getAttributes=function(){return x===void 0&&A(this),x};let v=t.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return v===!1&&(v=r.getProgramParameter(M,dd)),v},this.destroy=function(){n.releaseStatesOfProgram(this),r.deleteProgram(M),this.program=void 0},this.type=t.shaderType,this.name=t.shaderName,this.id=fd++,this.cacheKey=e,this.usedTimes=1,this.program=M,this.vertexShader=I,this.fragmentShader=R,this}let Ud=0;class Id{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(e){const t=e.vertexShader,n=e.fragmentShader,r=this._getShaderStage(t),s=this._getShaderStage(n),o=this._getShaderCacheForMaterial(e);return o.has(r)===!1&&(o.add(r),r.usedTimes++),o.has(s)===!1&&(o.add(s),s.usedTimes++),this}remove(e){const t=this.materialCache.get(e);for(const n of t)n.usedTimes--,n.usedTimes===0&&this.shaderCache.delete(n.code);return this.materialCache.delete(e),this}getVertexShaderID(e){return this._getShaderStage(e.vertexShader).id}getFragmentShaderID(e){return this._getShaderStage(e.fragmentShader).id}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(e){const t=this.materialCache;let n=t.get(e);return n===void 0&&(n=new Set,t.set(e,n)),n}_getShaderStage(e){const t=this.shaderCache;let n=t.get(e);return n===void 0&&(n=new Nd(e),t.set(e,n)),n}}class Nd{constructor(e){this.id=Ud++,this.code=e,this.usedTimes=0}}function Fd(i,e,t,n,r,s,o){const a=new Ia,l=new Id,u=new Set,h=[],f=r.logarithmicDepthBuffer,d=r.vertexTextures;let m=r.precision;const g={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distanceRGBA",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function M(x){return u.add(x),x===0?"uv":`uv${x}`}function p(x,v,w,H,B){const X=H.fog,K=B.geometry,k=x.isMeshStandardMaterial?H.environment:null,j=(x.isMeshStandardMaterial?t:e).get(x.envMap||k),V=j&&j.mapping===xi?j.image.height:null,re=g[x.type];x.precision!==null&&(m=r.getMaxPrecision(x.precision),m!==x.precision&&console.warn("THREE.WebGLProgram.getParameters:",x.precision,"not supported, using",m,"instead."));const ue=K.morphAttributes.position||K.morphAttributes.normal||K.morphAttributes.color,Me=ue!==void 0?ue.length:0;let Ue=0;K.morphAttributes.position!==void 0&&(Ue=1),K.morphAttributes.normal!==void 0&&(Ue=2),K.morphAttributes.color!==void 0&&(Ue=3);let $e,q,te,_e;if(re){const qe=Gt[re];$e=qe.vertexShader,q=qe.fragmentShader}else $e=x.vertexShader,q=x.fragmentShader,l.update(x),te=l.getVertexShaderID(x),_e=l.getFragmentShaderID(x);const se=i.getRenderTarget(),be=i.state.buffers.depth.getReversed(),we=B.isInstancedMesh===!0,Ie=B.isBatchedMesh===!0,tt=!!x.map,Be=!!x.matcap,it=!!j,U=!!x.aoMap,At=!!x.lightMap,Ne=!!x.bumpMap,Fe=!!x.normalMap,Ee=!!x.displacementMap,Je=!!x.emissiveMap,Se=!!x.metalnessMap,T=!!x.roughnessMap,_=x.anisotropy>0,N=x.clearcoat>0,Y=x.dispersion>0,Z=x.iridescence>0,W=x.sheen>0,ve=x.transmission>0,ae=_&&!!x.anisotropyMap,he=N&&!!x.clearcoatMap,ze=N&&!!x.clearcoatNormalMap,J=N&&!!x.clearcoatRoughnessMap,de=Z&&!!x.iridescenceMap,ye=Z&&!!x.iridescenceThicknessMap,Te=W&&!!x.sheenColorMap,fe=W&&!!x.sheenRoughnessMap,Oe=!!x.specularMap,Le=!!x.specularColorMap,Ze=!!x.specularIntensityMap,P=ve&&!!x.transmissionMap,ie=ve&&!!x.thicknessMap,G=!!x.gradientMap,$=!!x.alphaMap,ce=x.alphaTest>0,oe=!!x.alphaHash,Re=!!x.extensions;let nt=S0;x.toneMapped&&(se===null||se.isXRRenderTarget===!0)&&(nt=i.toneMapping);const ut={shaderID:re,shaderType:x.type,shaderName:x.name,vertexShader:$e,fragmentShader:q,defines:x.defines,customVertexShaderID:te,customFragmentShaderID:_e,isRawShaderMaterial:x.isRawShaderMaterial===!0,glslVersion:x.glslVersion,precision:m,batching:Ie,batchingColor:Ie&&B._colorsTexture!==null,instancing:we,instancingColor:we&&B.instanceColor!==null,instancingMorph:we&&B.morphTexture!==null,supportsVertexTextures:d,outputColorSpace:se===null?i.outputColorSpace:se.isXRRenderTarget===!0?se.texture.colorSpace:mn,alphaToCoverage:!!x.alphaToCoverage,map:tt,matcap:Be,envMap:it,envMapMode:it&&j.mapping,envMapCubeUVHeight:V,aoMap:U,lightMap:At,bumpMap:Ne,normalMap:Fe,displacementMap:d&&Ee,emissiveMap:Je,normalMapObjectSpace:Fe&&x.normalMapType===ko,normalMapTangentSpace:Fe&&x.normalMapType===Vo,metalnessMap:Se,roughnessMap:T,anisotropy:_,anisotropyMap:ae,clearcoat:N,clearcoatMap:he,clearcoatNormalMap:ze,clearcoatRoughnessMap:J,dispersion:Y,iridescence:Z,iridescenceMap:de,iridescenceThicknessMap:ye,sheen:W,sheenColorMap:Te,sheenRoughnessMap:fe,specularMap:Oe,specularColorMap:Le,specularIntensityMap:Ze,transmission:ve,transmissionMap:P,thicknessMap:ie,gradientMap:G,opaque:x.transparent===!1&&x.blending===an&&x.alphaToCoverage===!1,alphaMap:$,alphaTest:ce,alphaHash:oe,combine:x.combine,mapUv:tt&&M(x.map.channel),aoMapUv:U&&M(x.aoMap.channel),lightMapUv:At&&M(x.lightMap.channel),bumpMapUv:Ne&&M(x.bumpMap.channel),normalMapUv:Fe&&M(x.normalMap.channel),displacementMapUv:Ee&&M(x.displacementMap.channel),emissiveMapUv:Je&&M(x.emissiveMap.channel),metalnessMapUv:Se&&M(x.metalnessMap.channel),roughnessMapUv:T&&M(x.roughnessMap.channel),anisotropyMapUv:ae&&M(x.anisotropyMap.channel),clearcoatMapUv:he&&M(x.clearcoatMap.channel),clearcoatNormalMapUv:ze&&M(x.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:J&&M(x.clearcoatRoughnessMap.channel),iridescenceMapUv:de&&M(x.iridescenceMap.channel),iridescenceThicknessMapUv:ye&&M(x.iridescenceThicknessMap.channel),sheenColorMapUv:Te&&M(x.sheenColorMap.channel),sheenRoughnessMapUv:fe&&M(x.sheenRoughnessMap.channel),specularMapUv:Oe&&M(x.specularMap.channel),specularColorMapUv:Le&&M(x.specularColorMap.channel),specularIntensityMapUv:Ze&&M(x.specularIntensityMap.channel),transmissionMapUv:P&&M(x.transmissionMap.channel),thicknessMapUv:ie&&M(x.thicknessMap.channel),alphaMapUv:$&&M(x.alphaMap.channel),vertexTangents:!!K.attributes.tangent&&(Fe||_),vertexColors:x.vertexColors,vertexAlphas:x.vertexColors===!0&&!!K.attributes.color&&K.attributes.color.itemSize===4,pointsUvs:B.isPoints===!0&&!!K.attributes.uv&&(tt||$),fog:!!X,useFog:x.fog===!0,fogExp2:!!X&&X.isFogExp2,flatShading:x.flatShading===!0,sizeAttenuation:x.sizeAttenuation===!0,logarithmicDepthBuffer:f,reverseDepthBuffer:be,skinning:B.isSkinnedMesh===!0,morphTargets:K.morphAttributes.position!==void 0,morphNormals:K.morphAttributes.normal!==void 0,morphColors:K.morphAttributes.color!==void 0,morphTargetsCount:Me,morphTextureStride:Ue,numDirLights:v.directional.length,numPointLights:v.point.length,numSpotLights:v.spot.length,numSpotLightMaps:v.spotLightMap.length,numRectAreaLights:v.rectArea.length,numHemiLights:v.hemi.length,numDirLightShadows:v.directionalShadowMap.length,numPointLightShadows:v.pointShadowMap.length,numSpotLightShadows:v.spotShadowMap.length,numSpotLightShadowsWithMaps:v.numSpotLightShadowsWithMaps,numLightProbes:v.numLightProbes,numClippingPlanes:o.numPlanes,numClipIntersection:o.numIntersection,dithering:x.dithering,shadowMapEnabled:i.shadowMap.enabled&&w.length>0,shadowMapType:i.shadowMap.type,toneMapping:nt,decodeVideoTexture:tt&&x.map.isVideoTexture===!0&&He.getTransfer(x.map.colorSpace)===Ye,decodeVideoTextureEmissive:Je&&x.emissiveMap.isVideoTexture===!0&&He.getTransfer(x.emissiveMap.colorSpace)===Ye,premultipliedAlpha:x.premultipliedAlpha,doubleSided:x.side===t0,flipSided:x.side===xt,useDepthPacking:x.depthPacking>=0,depthPacking:x.depthPacking||0,index0AttributeName:x.index0AttributeName,extensionClipCullDistance:Re&&x.extensions.clipCullDistance===!0&&n.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(Re&&x.extensions.multiDraw===!0||Ie)&&n.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:n.has("KHR_parallel_shader_compile"),customProgramCacheKey:x.customProgramCacheKey()};return ut.vertexUv1s=u.has(1),ut.vertexUv2s=u.has(2),ut.vertexUv3s=u.has(3),u.clear(),ut}function c(x){const v=[];if(x.shaderID?v.push(x.shaderID):(v.push(x.customVertexShaderID),v.push(x.customFragmentShaderID)),x.defines!==void 0)for(const w in x.defines)v.push(w),v.push(x.defines[w]);return x.isRawShaderMaterial===!1&&(b(v,x),y(v,x),v.push(i.outputColorSpace)),v.push(x.customProgramCacheKey),v.join()}function b(x,v){x.push(v.precision),x.push(v.outputColorSpace),x.push(v.envMapMode),x.push(v.envMapCubeUVHeight),x.push(v.mapUv),x.push(v.alphaMapUv),x.push(v.lightMapUv),x.push(v.aoMapUv),x.push(v.bumpMapUv),x.push(v.normalMapUv),x.push(v.displacementMapUv),x.push(v.emissiveMapUv),x.push(v.metalnessMapUv),x.push(v.roughnessMapUv),x.push(v.anisotropyMapUv),x.push(v.clearcoatMapUv),x.push(v.clearcoatNormalMapUv),x.push(v.clearcoatRoughnessMapUv),x.push(v.iridescenceMapUv),x.push(v.iridescenceThicknessMapUv),x.push(v.sheenColorMapUv),x.push(v.sheenRoughnessMapUv),x.push(v.specularMapUv),x.push(v.specularColorMapUv),x.push(v.specularIntensityMapUv),x.push(v.transmissionMapUv),x.push(v.thicknessMapUv),x.push(v.combine),x.push(v.fogExp2),x.push(v.sizeAttenuation),x.push(v.morphTargetsCount),x.push(v.morphAttributeCount),x.push(v.numDirLights),x.push(v.numPointLights),x.push(v.numSpotLights),x.push(v.numSpotLightMaps),x.push(v.numHemiLights),x.push(v.numRectAreaLights),x.push(v.numDirLightShadows),x.push(v.numPointLightShadows),x.push(v.numSpotLightShadows),x.push(v.numSpotLightShadowsWithMaps),x.push(v.numLightProbes),x.push(v.shadowMapType),x.push(v.toneMapping),x.push(v.numClippingPlanes),x.push(v.numClipIntersection),x.push(v.depthPacking)}function y(x,v){a.disableAll(),v.supportsVertexTextures&&a.enable(0),v.instancing&&a.enable(1),v.instancingColor&&a.enable(2),v.instancingMorph&&a.enable(3),v.matcap&&a.enable(4),v.envMap&&a.enable(5),v.normalMapObjectSpace&&a.enable(6),v.normalMapTangentSpace&&a.enable(7),v.clearcoat&&a.enable(8),v.iridescence&&a.enable(9),v.alphaTest&&a.enable(10),v.vertexColors&&a.enable(11),v.vertexAlphas&&a.enable(12),v.vertexUv1s&&a.enable(13),v.vertexUv2s&&a.enable(14),v.vertexUv3s&&a.enable(15),v.vertexTangents&&a.enable(16),v.anisotropy&&a.enable(17),v.alphaHash&&a.enable(18),v.batching&&a.enable(19),v.dispersion&&a.enable(20),v.batchingColor&&a.enable(21),x.push(a.mask),a.disableAll(),v.fog&&a.enable(0),v.useFog&&a.enable(1),v.flatShading&&a.enable(2),v.logarithmicDepthBuffer&&a.enable(3),v.reverseDepthBuffer&&a.enable(4),v.skinning&&a.enable(5),v.morphTargets&&a.enable(6),v.morphNormals&&a.enable(7),v.morphColors&&a.enable(8),v.premultipliedAlpha&&a.enable(9),v.shadowMapEnabled&&a.enable(10),v.doubleSided&&a.enable(11),v.flipSided&&a.enable(12),v.useDepthPacking&&a.enable(13),v.dithering&&a.enable(14),v.transmission&&a.enable(15),v.sheen&&a.enable(16),v.opaque&&a.enable(17),v.pointsUvs&&a.enable(18),v.decodeVideoTexture&&a.enable(19),v.decodeVideoTextureEmissive&&a.enable(20),v.alphaToCoverage&&a.enable(21),x.push(a.mask)}function E(x){const v=g[x.type];let w;if(v){const H=Gt[v];w=vl.clone(H.uniforms)}else w=x.uniforms;return w}function I(x,v){let w;for(let H=0,B=h.length;H<B;H++){const X=h[H];if(X.cacheKey===v){w=X,++w.usedTimes;break}}return w===void 0&&(w=new Dd(i,v,x,s),h.push(w)),w}function R(x){if(--x.usedTimes===0){const v=h.indexOf(x);h[v]=h[h.length-1],h.pop(),x.destroy()}}function A(x){l.remove(x)}function C(){l.dispose()}return{getParameters:p,getProgramCacheKey:c,getUniforms:E,acquireProgram:I,releaseProgram:R,releaseShaderCache:A,programs:h,dispose:C}}function Od(){let i=new WeakMap;function e(o){return i.has(o)}function t(o){let a=i.get(o);return a===void 0&&(a={},i.set(o,a)),a}function n(o){i.delete(o)}function r(o,a,l){i.get(o)[a]=l}function s(){i=new WeakMap}return{has:e,get:t,remove:n,update:r,dispose:s}}function Bd(i,e){return i.groupOrder!==e.groupOrder?i.groupOrder-e.groupOrder:i.renderOrder!==e.renderOrder?i.renderOrder-e.renderOrder:i.material.id!==e.material.id?i.material.id-e.material.id:i.z!==e.z?i.z-e.z:i.id-e.id}function aa(i,e){return i.groupOrder!==e.groupOrder?i.groupOrder-e.groupOrder:i.renderOrder!==e.renderOrder?i.renderOrder-e.renderOrder:i.z!==e.z?e.z-i.z:i.id-e.id}function oa(){const i=[];let e=0;const t=[],n=[],r=[];function s(){e=0,t.length=0,n.length=0,r.length=0}function o(f,d,m,g,M,p){let c=i[e];return c===void 0?(c={id:f.id,object:f,geometry:d,material:m,groupOrder:g,renderOrder:f.renderOrder,z:M,group:p},i[e]=c):(c.id=f.id,c.object=f,c.geometry=d,c.material=m,c.groupOrder=g,c.renderOrder=f.renderOrder,c.z=M,c.group=p),e++,c}function a(f,d,m,g,M,p){const c=o(f,d,m,g,M,p);m.transmission>0?n.push(c):m.transparent===!0?r.push(c):t.push(c)}function l(f,d,m,g,M,p){const c=o(f,d,m,g,M,p);m.transmission>0?n.unshift(c):m.transparent===!0?r.unshift(c):t.unshift(c)}function u(f,d){t.length>1&&t.sort(f||Bd),n.length>1&&n.sort(d||aa),r.length>1&&r.sort(d||aa)}function h(){for(let f=e,d=i.length;f<d;f++){const m=i[f];if(m.id===null)break;m.id=null,m.object=null,m.geometry=null,m.material=null,m.group=null}}return{opaque:t,transmissive:n,transparent:r,init:s,push:a,unshift:l,finish:h,sort:u}}function zd(){let i=new WeakMap;function e(n,r){const s=i.get(n);let o;return s===void 0?(o=new oa,i.set(n,[o])):r>=s.length?(o=new oa,s.push(o)):o=s[r],o}function t(){i=new WeakMap}return{get:e,dispose:t}}function Hd(){const i={};return{get:function(e){if(i[e.id]!==void 0)return i[e.id];let t;switch(e.type){case"DirectionalLight":t={direction:new F,color:new ke};break;case"SpotLight":t={position:new F,direction:new F,color:new ke,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":t={position:new F,color:new ke,distance:0,decay:0};break;case"HemisphereLight":t={direction:new F,skyColor:new ke,groundColor:new ke};break;case"RectAreaLight":t={color:new ke,position:new F,halfWidth:new F,halfHeight:new F};break}return i[e.id]=t,t}}}function Gd(){const i={};return{get:function(e){if(i[e.id]!==void 0)return i[e.id];let t;switch(e.type){case"DirectionalLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Ke};break;case"SpotLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Ke};break;case"PointLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Ke,shadowCameraNear:1,shadowCameraFar:1e3};break}return i[e.id]=t,t}}}let Vd=0;function kd(i,e){return(e.castShadow?2:0)-(i.castShadow?2:0)+(e.map?1:0)-(i.map?1:0)}function Wd(i){const e=new Hd,t=Gd(),n={version:0,hash:{directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let u=0;u<9;u++)n.probe.push(new F);const r=new F,s=new st,o=new st;function a(u){let h=0,f=0,d=0;for(let x=0;x<9;x++)n.probe[x].set(0,0,0);let m=0,g=0,M=0,p=0,c=0,b=0,y=0,E=0,I=0,R=0,A=0;u.sort(kd);for(let x=0,v=u.length;x<v;x++){const w=u[x],H=w.color,B=w.intensity,X=w.distance,K=w.shadow&&w.shadow.map?w.shadow.map.texture:null;if(w.isAmbientLight)h+=H.r*B,f+=H.g*B,d+=H.b*B;else if(w.isLightProbe){for(let k=0;k<9;k++)n.probe[k].addScaledVector(w.sh.coefficients[k],B);A++}else if(w.isDirectionalLight){const k=e.get(w);if(k.color.copy(w.color).multiplyScalar(w.intensity),w.castShadow){const j=w.shadow,V=t.get(w);V.shadowIntensity=j.intensity,V.shadowBias=j.bias,V.shadowNormalBias=j.normalBias,V.shadowRadius=j.radius,V.shadowMapSize=j.mapSize,n.directionalShadow[m]=V,n.directionalShadowMap[m]=K,n.directionalShadowMatrix[m]=w.shadow.matrix,b++}n.directional[m]=k,m++}else if(w.isSpotLight){const k=e.get(w);k.position.setFromMatrixPosition(w.matrixWorld),k.color.copy(H).multiplyScalar(B),k.distance=X,k.coneCos=Math.cos(w.angle),k.penumbraCos=Math.cos(w.angle*(1-w.penumbra)),k.decay=w.decay,n.spot[M]=k;const j=w.shadow;if(w.map&&(n.spotLightMap[I]=w.map,I++,j.updateMatrices(w),w.castShadow&&R++),n.spotLightMatrix[M]=j.matrix,w.castShadow){const V=t.get(w);V.shadowIntensity=j.intensity,V.shadowBias=j.bias,V.shadowNormalBias=j.normalBias,V.shadowRadius=j.radius,V.shadowMapSize=j.mapSize,n.spotShadow[M]=V,n.spotShadowMap[M]=K,E++}M++}else if(w.isRectAreaLight){const k=e.get(w);k.color.copy(H).multiplyScalar(B),k.halfWidth.set(w.width*.5,0,0),k.halfHeight.set(0,w.height*.5,0),n.rectArea[p]=k,p++}else if(w.isPointLight){const k=e.get(w);if(k.color.copy(w.color).multiplyScalar(w.intensity),k.distance=w.distance,k.decay=w.decay,w.castShadow){const j=w.shadow,V=t.get(w);V.shadowIntensity=j.intensity,V.shadowBias=j.bias,V.shadowNormalBias=j.normalBias,V.shadowRadius=j.radius,V.shadowMapSize=j.mapSize,V.shadowCameraNear=j.camera.near,V.shadowCameraFar=j.camera.far,n.pointShadow[g]=V,n.pointShadowMap[g]=K,n.pointShadowMatrix[g]=w.shadow.matrix,y++}n.point[g]=k,g++}else if(w.isHemisphereLight){const k=e.get(w);k.skyColor.copy(w.color).multiplyScalar(B),k.groundColor.copy(w.groundColor).multiplyScalar(B),n.hemi[c]=k,c++}}p>0&&(i.has("OES_texture_float_linear")===!0?(n.rectAreaLTC1=ne.LTC_FLOAT_1,n.rectAreaLTC2=ne.LTC_FLOAT_2):(n.rectAreaLTC1=ne.LTC_HALF_1,n.rectAreaLTC2=ne.LTC_HALF_2)),n.ambient[0]=h,n.ambient[1]=f,n.ambient[2]=d;const C=n.hash;(C.directionalLength!==m||C.pointLength!==g||C.spotLength!==M||C.rectAreaLength!==p||C.hemiLength!==c||C.numDirectionalShadows!==b||C.numPointShadows!==y||C.numSpotShadows!==E||C.numSpotMaps!==I||C.numLightProbes!==A)&&(n.directional.length=m,n.spot.length=M,n.rectArea.length=p,n.point.length=g,n.hemi.length=c,n.directionalShadow.length=b,n.directionalShadowMap.length=b,n.pointShadow.length=y,n.pointShadowMap.length=y,n.spotShadow.length=E,n.spotShadowMap.length=E,n.directionalShadowMatrix.length=b,n.pointShadowMatrix.length=y,n.spotLightMatrix.length=E+I-R,n.spotLightMap.length=I,n.numSpotLightShadowsWithMaps=R,n.numLightProbes=A,C.directionalLength=m,C.pointLength=g,C.spotLength=M,C.rectAreaLength=p,C.hemiLength=c,C.numDirectionalShadows=b,C.numPointShadows=y,C.numSpotShadows=E,C.numSpotMaps=I,C.numLightProbes=A,n.version=Vd++)}function l(u,h){let f=0,d=0,m=0,g=0,M=0;const p=h.matrixWorldInverse;for(let c=0,b=u.length;c<b;c++){const y=u[c];if(y.isDirectionalLight){const E=n.directional[f];E.direction.setFromMatrixPosition(y.matrixWorld),r.setFromMatrixPosition(y.target.matrixWorld),E.direction.sub(r),E.direction.transformDirection(p),f++}else if(y.isSpotLight){const E=n.spot[m];E.position.setFromMatrixPosition(y.matrixWorld),E.position.applyMatrix4(p),E.direction.setFromMatrixPosition(y.matrixWorld),r.setFromMatrixPosition(y.target.matrixWorld),E.direction.sub(r),E.direction.transformDirection(p),m++}else if(y.isRectAreaLight){const E=n.rectArea[g];E.position.setFromMatrixPosition(y.matrixWorld),E.position.applyMatrix4(p),o.identity(),s.copy(y.matrixWorld),s.premultiply(p),o.extractRotation(s),E.halfWidth.set(y.width*.5,0,0),E.halfHeight.set(0,y.height*.5,0),E.halfWidth.applyMatrix4(o),E.halfHeight.applyMatrix4(o),g++}else if(y.isPointLight){const E=n.point[d];E.position.setFromMatrixPosition(y.matrixWorld),E.position.applyMatrix4(p),d++}else if(y.isHemisphereLight){const E=n.hemi[M];E.direction.setFromMatrixPosition(y.matrixWorld),E.direction.transformDirection(p),M++}}}return{setup:a,setupView:l,state:n}}function la(i){const e=new Wd(i),t=[],n=[];function r(h){u.camera=h,t.length=0,n.length=0}function s(h){t.push(h)}function o(h){n.push(h)}function a(){e.setup(t)}function l(h){e.setupView(t,h)}const u={lightsArray:t,shadowsArray:n,camera:null,lights:e,transmissionRenderTarget:{}};return{init:r,state:u,setupLights:a,setupLightsView:l,pushLight:s,pushShadow:o}}function Xd(i){let e=new WeakMap;function t(r,s=0){const o=e.get(r);let a;return o===void 0?(a=new la(i),e.set(r,[a])):s>=o.length?(a=new la(i),o.push(a)):a=o[s],a}function n(){e=new WeakMap}return{get:t,dispose:n}}class qd extends Nn{static get type(){return"MeshDepthMaterial"}constructor(e){super(),this.isMeshDepthMaterial=!0,this.depthPacking=Ho,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(e)}copy(e){return super.copy(e),this.depthPacking=e.depthPacking,this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this}}class Yd extends Nn{static get type(){return"MeshDistanceMaterial"}constructor(e){super(),this.isMeshDistanceMaterial=!0,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(e)}copy(e){return super.copy(e),this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this}}const $d=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,Kd=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
#include <packing>
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = unpackRGBATo2Half( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution ) );
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = unpackRGBAToDepth( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution ) );
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( squared_mean - mean * mean );
	gl_FragColor = pack2HalfToRGBA( vec2( mean, std_dev ) );
}`;function Zd(i,e,t){let n=new Va;const r=new Ke,s=new Ke,o=new rt,a=new qd({depthPacking:Go}),l=new Yd,u={},h=t.maxTextureSize,f={[E0]:xt,[xt]:E0,[t0]:t0},d=new Wt({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new Ke},radius:{value:4}},vertexShader:$d,fragmentShader:Kd}),m=d.clone();m.defines.HORIZONTAL_PASS=1;const g=new kt;g.setAttribute("position",new mt(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));const M=new r0(g,d),p=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=ga;let c=this.type;this.render=function(R,A,C){if(p.enabled===!1||p.autoUpdate===!1&&p.needsUpdate===!1||R.length===0)return;const x=i.getRenderTarget(),v=i.getActiveCubeFace(),w=i.getActiveMipmapLevel(),H=i.state;H.setBlending(M0),H.buffers.color.setClear(1,1,1,1),H.buffers.depth.setTest(!0),H.setScissorTest(!1);const B=c!==Qt&&this.type===Qt,X=c===Qt&&this.type!==Qt;for(let K=0,k=R.length;K<k;K++){const j=R[K],V=j.shadow;if(V===void 0){console.warn("THREE.WebGLShadowMap:",j,"has no shadow.");continue}if(V.autoUpdate===!1&&V.needsUpdate===!1)continue;r.copy(V.mapSize);const re=V.getFrameExtents();if(r.multiply(re),s.copy(V.mapSize),(r.x>h||r.y>h)&&(r.x>h&&(s.x=Math.floor(h/re.x),r.x=s.x*re.x,V.mapSize.x=s.x),r.y>h&&(s.y=Math.floor(h/re.y),r.y=s.y*re.y,V.mapSize.y=s.y)),V.map===null||B===!0||X===!0){const Me=this.type!==Qt?{minFilter:zt,magFilter:zt}:{};V.map!==null&&V.map.dispose(),V.map=new H0(r.x,r.y,Me),V.map.texture.name=j.name+".shadowMap",V.camera.updateProjectionMatrix()}i.setRenderTarget(V.map),i.clear();const ue=V.getViewportCount();for(let Me=0;Me<ue;Me++){const Ue=V.getViewport(Me);o.set(s.x*Ue.x,s.y*Ue.y,s.x*Ue.z,s.y*Ue.w),H.viewport(o),V.updateMatrices(j,Me),n=V.getFrustum(),E(A,C,V.camera,j,this.type)}V.isPointLightShadow!==!0&&this.type===Qt&&b(V,C),V.needsUpdate=!1}c=this.type,p.needsUpdate=!1,i.setRenderTarget(x,v,w)};function b(R,A){const C=e.update(M);d.defines.VSM_SAMPLES!==R.blurSamples&&(d.defines.VSM_SAMPLES=R.blurSamples,m.defines.VSM_SAMPLES=R.blurSamples,d.needsUpdate=!0,m.needsUpdate=!0),R.mapPass===null&&(R.mapPass=new H0(r.x,r.y)),d.uniforms.shadow_pass.value=R.map.texture,d.uniforms.resolution.value=R.mapSize,d.uniforms.radius.value=R.radius,i.setRenderTarget(R.mapPass),i.clear(),i.renderBufferDirect(A,null,C,d,M,null),m.uniforms.shadow_pass.value=R.mapPass.texture,m.uniforms.resolution.value=R.mapSize,m.uniforms.radius.value=R.radius,i.setRenderTarget(R.map),i.clear(),i.renderBufferDirect(A,null,C,m,M,null)}function y(R,A,C,x){let v=null;const w=C.isPointLight===!0?R.customDistanceMaterial:R.customDepthMaterial;if(w!==void 0)v=w;else if(v=C.isPointLight===!0?l:a,i.localClippingEnabled&&A.clipShadows===!0&&Array.isArray(A.clippingPlanes)&&A.clippingPlanes.length!==0||A.displacementMap&&A.displacementScale!==0||A.alphaMap&&A.alphaTest>0||A.map&&A.alphaTest>0){const H=v.uuid,B=A.uuid;let X=u[H];X===void 0&&(X={},u[H]=X);let K=X[B];K===void 0&&(K=v.clone(),X[B]=K,A.addEventListener("dispose",I)),v=K}if(v.visible=A.visible,v.wireframe=A.wireframe,x===Qt?v.side=A.shadowSide!==null?A.shadowSide:A.side:v.side=A.shadowSide!==null?A.shadowSide:f[A.side],v.alphaMap=A.alphaMap,v.alphaTest=A.alphaTest,v.map=A.map,v.clipShadows=A.clipShadows,v.clippingPlanes=A.clippingPlanes,v.clipIntersection=A.clipIntersection,v.displacementMap=A.displacementMap,v.displacementScale=A.displacementScale,v.displacementBias=A.displacementBias,v.wireframeLinewidth=A.wireframeLinewidth,v.linewidth=A.linewidth,C.isPointLight===!0&&v.isMeshDistanceMaterial===!0){const H=i.properties.get(v);H.light=C}return v}function E(R,A,C,x,v){if(R.visible===!1)return;if(R.layers.test(A.layers)&&(R.isMesh||R.isLine||R.isPoints)&&(R.castShadow||R.receiveShadow&&v===Qt)&&(!R.frustumCulled||n.intersectsObject(R))){R.modelViewMatrix.multiplyMatrices(C.matrixWorldInverse,R.matrixWorld);const B=e.update(R),X=R.material;if(Array.isArray(X)){const K=B.groups;for(let k=0,j=K.length;k<j;k++){const V=K[k],re=X[V.materialIndex];if(re&&re.visible){const ue=y(R,re,x,v);R.onBeforeShadow(i,R,A,C,B,ue,V),i.renderBufferDirect(C,null,B,ue,R,V),R.onAfterShadow(i,R,A,C,B,ue,V)}}}else if(X.visible){const K=y(R,X,x,v);R.onBeforeShadow(i,R,A,C,B,K,null),i.renderBufferDirect(C,null,B,K,R,null),R.onAfterShadow(i,R,A,C,B,K,null)}}const H=R.children;for(let B=0,X=H.length;B<X;B++)E(H[B],A,C,x,v)}function I(R){R.target.removeEventListener("dispose",I);for(const C in u){const x=u[C],v=R.target.uuid;v in x&&(x[v].dispose(),delete x[v])}}}const jd={[or]:lr,[cr]:dr,[ur]:fr,[cn]:hr,[lr]:or,[dr]:cr,[fr]:ur,[hr]:cn};function Jd(i,e){function t(){let P=!1;const ie=new rt;let G=null;const $=new rt(0,0,0,0);return{setMask:function(ce){G!==ce&&!P&&(i.colorMask(ce,ce,ce,ce),G=ce)},setLocked:function(ce){P=ce},setClear:function(ce,oe,Re,nt,ut){ut===!0&&(ce*=nt,oe*=nt,Re*=nt),ie.set(ce,oe,Re,nt),$.equals(ie)===!1&&(i.clearColor(ce,oe,Re,nt),$.copy(ie))},reset:function(){P=!1,G=null,$.set(-1,0,0,0)}}}function n(){let P=!1,ie=!1,G=null,$=null,ce=null;return{setReversed:function(oe){if(ie!==oe){const Re=e.get("EXT_clip_control");ie?Re.clipControlEXT(Re.LOWER_LEFT_EXT,Re.ZERO_TO_ONE_EXT):Re.clipControlEXT(Re.LOWER_LEFT_EXT,Re.NEGATIVE_ONE_TO_ONE_EXT);const nt=ce;ce=null,this.setClear(nt)}ie=oe},getReversed:function(){return ie},setTest:function(oe){oe?se(i.DEPTH_TEST):be(i.DEPTH_TEST)},setMask:function(oe){G!==oe&&!P&&(i.depthMask(oe),G=oe)},setFunc:function(oe){if(ie&&(oe=jd[oe]),$!==oe){switch(oe){case or:i.depthFunc(i.NEVER);break;case lr:i.depthFunc(i.ALWAYS);break;case cr:i.depthFunc(i.LESS);break;case cn:i.depthFunc(i.LEQUAL);break;case ur:i.depthFunc(i.EQUAL);break;case hr:i.depthFunc(i.GEQUAL);break;case dr:i.depthFunc(i.GREATER);break;case fr:i.depthFunc(i.NOTEQUAL);break;default:i.depthFunc(i.LEQUAL)}$=oe}},setLocked:function(oe){P=oe},setClear:function(oe){ce!==oe&&(ie&&(oe=1-oe),i.clearDepth(oe),ce=oe)},reset:function(){P=!1,G=null,$=null,ce=null,ie=!1}}}function r(){let P=!1,ie=null,G=null,$=null,ce=null,oe=null,Re=null,nt=null,ut=null;return{setTest:function(qe){P||(qe?se(i.STENCIL_TEST):be(i.STENCIL_TEST))},setMask:function(qe){ie!==qe&&!P&&(i.stencilMask(qe),ie=qe)},setFunc:function(qe,Pt,Xt){(G!==qe||$!==Pt||ce!==Xt)&&(i.stencilFunc(qe,Pt,Xt),G=qe,$=Pt,ce=Xt)},setOp:function(qe,Pt,Xt){(oe!==qe||Re!==Pt||nt!==Xt)&&(i.stencilOp(qe,Pt,Xt),oe=qe,Re=Pt,nt=Xt)},setLocked:function(qe){P=qe},setClear:function(qe){ut!==qe&&(i.clearStencil(qe),ut=qe)},reset:function(){P=!1,ie=null,G=null,$=null,ce=null,oe=null,Re=null,nt=null,ut=null}}}const s=new t,o=new n,a=new r,l=new WeakMap,u=new WeakMap;let h={},f={},d=new WeakMap,m=[],g=null,M=!1,p=null,c=null,b=null,y=null,E=null,I=null,R=null,A=new ke(0,0,0),C=0,x=!1,v=null,w=null,H=null,B=null,X=null;const K=i.getParameter(i.MAX_COMBINED_TEXTURE_IMAGE_UNITS);let k=!1,j=0;const V=i.getParameter(i.VERSION);V.indexOf("WebGL")!==-1?(j=parseFloat(/^WebGL (\d)/.exec(V)[1]),k=j>=1):V.indexOf("OpenGL ES")!==-1&&(j=parseFloat(/^OpenGL ES (\d)/.exec(V)[1]),k=j>=2);let re=null,ue={};const Me=i.getParameter(i.SCISSOR_BOX),Ue=i.getParameter(i.VIEWPORT),$e=new rt().fromArray(Me),q=new rt().fromArray(Ue);function te(P,ie,G,$){const ce=new Uint8Array(4),oe=i.createTexture();i.bindTexture(P,oe),i.texParameteri(P,i.TEXTURE_MIN_FILTER,i.NEAREST),i.texParameteri(P,i.TEXTURE_MAG_FILTER,i.NEAREST);for(let Re=0;Re<G;Re++)P===i.TEXTURE_3D||P===i.TEXTURE_2D_ARRAY?i.texImage3D(ie,0,i.RGBA,1,1,$,0,i.RGBA,i.UNSIGNED_BYTE,ce):i.texImage2D(ie+Re,0,i.RGBA,1,1,0,i.RGBA,i.UNSIGNED_BYTE,ce);return oe}const _e={};_e[i.TEXTURE_2D]=te(i.TEXTURE_2D,i.TEXTURE_2D,1),_e[i.TEXTURE_CUBE_MAP]=te(i.TEXTURE_CUBE_MAP,i.TEXTURE_CUBE_MAP_POSITIVE_X,6),_e[i.TEXTURE_2D_ARRAY]=te(i.TEXTURE_2D_ARRAY,i.TEXTURE_2D_ARRAY,1,1),_e[i.TEXTURE_3D]=te(i.TEXTURE_3D,i.TEXTURE_3D,1,1),s.setClear(0,0,0,1),o.setClear(1),a.setClear(0),se(i.DEPTH_TEST),o.setFunc(cn),Ne(!1),Fe(fs),se(i.CULL_FACE),U(M0);function se(P){h[P]!==!0&&(i.enable(P),h[P]=!0)}function be(P){h[P]!==!1&&(i.disable(P),h[P]=!1)}function we(P,ie){return f[P]!==ie?(i.bindFramebuffer(P,ie),f[P]=ie,P===i.DRAW_FRAMEBUFFER&&(f[i.FRAMEBUFFER]=ie),P===i.FRAMEBUFFER&&(f[i.DRAW_FRAMEBUFFER]=ie),!0):!1}function Ie(P,ie){let G=m,$=!1;if(P){G=d.get(ie),G===void 0&&(G=[],d.set(ie,G));const ce=P.textures;if(G.length!==ce.length||G[0]!==i.COLOR_ATTACHMENT0){for(let oe=0,Re=ce.length;oe<Re;oe++)G[oe]=i.COLOR_ATTACHMENT0+oe;G.length=ce.length,$=!0}}else G[0]!==i.BACK&&(G[0]=i.BACK,$=!0);$&&i.drawBuffers(G)}function tt(P){return g!==P?(i.useProgram(P),g=P,!0):!1}const Be={[I0]:i.FUNC_ADD,[fo]:i.FUNC_SUBTRACT,[po]:i.FUNC_REVERSE_SUBTRACT};Be[mo]=i.MIN,Be[go]=i.MAX;const it={[_o]:i.ZERO,[vo]:i.ONE,[xo]:i.SRC_COLOR,[sr]:i.SRC_ALPHA,[To]:i.SRC_ALPHA_SATURATE,[yo]:i.DST_COLOR,[So]:i.DST_ALPHA,[Mo]:i.ONE_MINUS_SRC_COLOR,[ar]:i.ONE_MINUS_SRC_ALPHA,[bo]:i.ONE_MINUS_DST_COLOR,[Eo]:i.ONE_MINUS_DST_ALPHA,[Ao]:i.CONSTANT_COLOR,[wo]:i.ONE_MINUS_CONSTANT_COLOR,[Ro]:i.CONSTANT_ALPHA,[Co]:i.ONE_MINUS_CONSTANT_ALPHA};function U(P,ie,G,$,ce,oe,Re,nt,ut,qe){if(P===M0){M===!0&&(be(i.BLEND),M=!1);return}if(M===!1&&(se(i.BLEND),M=!0),P!==ho){if(P!==p||qe!==x){if((c!==I0||E!==I0)&&(i.blendEquation(i.FUNC_ADD),c=I0,E=I0),qe)switch(P){case an:i.blendFuncSeparate(i.ONE,i.ONE_MINUS_SRC_ALPHA,i.ONE,i.ONE_MINUS_SRC_ALPHA);break;case pi:i.blendFunc(i.ONE,i.ONE);break;case ps:i.blendFuncSeparate(i.ZERO,i.ONE_MINUS_SRC_COLOR,i.ZERO,i.ONE);break;case ms:i.blendFuncSeparate(i.ZERO,i.SRC_COLOR,i.ZERO,i.SRC_ALPHA);break;default:console.error("THREE.WebGLState: Invalid blending: ",P);break}else switch(P){case an:i.blendFuncSeparate(i.SRC_ALPHA,i.ONE_MINUS_SRC_ALPHA,i.ONE,i.ONE_MINUS_SRC_ALPHA);break;case pi:i.blendFunc(i.SRC_ALPHA,i.ONE);break;case ps:i.blendFuncSeparate(i.ZERO,i.ONE_MINUS_SRC_COLOR,i.ZERO,i.ONE);break;case ms:i.blendFunc(i.ZERO,i.SRC_COLOR);break;default:console.error("THREE.WebGLState: Invalid blending: ",P);break}b=null,y=null,I=null,R=null,A.set(0,0,0),C=0,p=P,x=qe}return}ce=ce||ie,oe=oe||G,Re=Re||$,(ie!==c||ce!==E)&&(i.blendEquationSeparate(Be[ie],Be[ce]),c=ie,E=ce),(G!==b||$!==y||oe!==I||Re!==R)&&(i.blendFuncSeparate(it[G],it[$],it[oe],it[Re]),b=G,y=$,I=oe,R=Re),(nt.equals(A)===!1||ut!==C)&&(i.blendColor(nt.r,nt.g,nt.b,ut),A.copy(nt),C=ut),p=P,x=!1}function At(P,ie){P.side===t0?be(i.CULL_FACE):se(i.CULL_FACE);let G=P.side===xt;ie&&(G=!G),Ne(G),P.blending===an&&P.transparent===!1?U(M0):U(P.blending,P.blendEquation,P.blendSrc,P.blendDst,P.blendEquationAlpha,P.blendSrcAlpha,P.blendDstAlpha,P.blendColor,P.blendAlpha,P.premultipliedAlpha),o.setFunc(P.depthFunc),o.setTest(P.depthTest),o.setMask(P.depthWrite),s.setMask(P.colorWrite);const $=P.stencilWrite;a.setTest($),$&&(a.setMask(P.stencilWriteMask),a.setFunc(P.stencilFunc,P.stencilRef,P.stencilFuncMask),a.setOp(P.stencilFail,P.stencilZFail,P.stencilZPass)),Je(P.polygonOffset,P.polygonOffsetFactor,P.polygonOffsetUnits),P.alphaToCoverage===!0?se(i.SAMPLE_ALPHA_TO_COVERAGE):be(i.SAMPLE_ALPHA_TO_COVERAGE)}function Ne(P){v!==P&&(P?i.frontFace(i.CW):i.frontFace(i.CCW),v=P)}function Fe(P){P!==lo?(se(i.CULL_FACE),P!==w&&(P===fs?i.cullFace(i.BACK):P===co?i.cullFace(i.FRONT):i.cullFace(i.FRONT_AND_BACK))):be(i.CULL_FACE),w=P}function Ee(P){P!==H&&(k&&i.lineWidth(P),H=P)}function Je(P,ie,G){P?(se(i.POLYGON_OFFSET_FILL),(B!==ie||X!==G)&&(i.polygonOffset(ie,G),B=ie,X=G)):be(i.POLYGON_OFFSET_FILL)}function Se(P){P?se(i.SCISSOR_TEST):be(i.SCISSOR_TEST)}function T(P){P===void 0&&(P=i.TEXTURE0+K-1),re!==P&&(i.activeTexture(P),re=P)}function _(P,ie,G){G===void 0&&(re===null?G=i.TEXTURE0+K-1:G=re);let $=ue[G];$===void 0&&($={type:void 0,texture:void 0},ue[G]=$),($.type!==P||$.texture!==ie)&&(re!==G&&(i.activeTexture(G),re=G),i.bindTexture(P,ie||_e[P]),$.type=P,$.texture=ie)}function N(){const P=ue[re];P!==void 0&&P.type!==void 0&&(i.bindTexture(P.type,null),P.type=void 0,P.texture=void 0)}function Y(){try{i.compressedTexImage2D.apply(i,arguments)}catch(P){console.error("THREE.WebGLState:",P)}}function Z(){try{i.compressedTexImage3D.apply(i,arguments)}catch(P){console.error("THREE.WebGLState:",P)}}function W(){try{i.texSubImage2D.apply(i,arguments)}catch(P){console.error("THREE.WebGLState:",P)}}function ve(){try{i.texSubImage3D.apply(i,arguments)}catch(P){console.error("THREE.WebGLState:",P)}}function ae(){try{i.compressedTexSubImage2D.apply(i,arguments)}catch(P){console.error("THREE.WebGLState:",P)}}function he(){try{i.compressedTexSubImage3D.apply(i,arguments)}catch(P){console.error("THREE.WebGLState:",P)}}function ze(){try{i.texStorage2D.apply(i,arguments)}catch(P){console.error("THREE.WebGLState:",P)}}function J(){try{i.texStorage3D.apply(i,arguments)}catch(P){console.error("THREE.WebGLState:",P)}}function de(){try{i.texImage2D.apply(i,arguments)}catch(P){console.error("THREE.WebGLState:",P)}}function ye(){try{i.texImage3D.apply(i,arguments)}catch(P){console.error("THREE.WebGLState:",P)}}function Te(P){$e.equals(P)===!1&&(i.scissor(P.x,P.y,P.z,P.w),$e.copy(P))}function fe(P){q.equals(P)===!1&&(i.viewport(P.x,P.y,P.z,P.w),q.copy(P))}function Oe(P,ie){let G=u.get(ie);G===void 0&&(G=new WeakMap,u.set(ie,G));let $=G.get(P);$===void 0&&($=i.getUniformBlockIndex(ie,P.name),G.set(P,$))}function Le(P,ie){const $=u.get(ie).get(P);l.get(ie)!==$&&(i.uniformBlockBinding(ie,$,P.__bindingPointIndex),l.set(ie,$))}function Ze(){i.disable(i.BLEND),i.disable(i.CULL_FACE),i.disable(i.DEPTH_TEST),i.disable(i.POLYGON_OFFSET_FILL),i.disable(i.SCISSOR_TEST),i.disable(i.STENCIL_TEST),i.disable(i.SAMPLE_ALPHA_TO_COVERAGE),i.blendEquation(i.FUNC_ADD),i.blendFunc(i.ONE,i.ZERO),i.blendFuncSeparate(i.ONE,i.ZERO,i.ONE,i.ZERO),i.blendColor(0,0,0,0),i.colorMask(!0,!0,!0,!0),i.clearColor(0,0,0,0),i.depthMask(!0),i.depthFunc(i.LESS),o.setReversed(!1),i.clearDepth(1),i.stencilMask(4294967295),i.stencilFunc(i.ALWAYS,0,4294967295),i.stencilOp(i.KEEP,i.KEEP,i.KEEP),i.clearStencil(0),i.cullFace(i.BACK),i.frontFace(i.CCW),i.polygonOffset(0,0),i.activeTexture(i.TEXTURE0),i.bindFramebuffer(i.FRAMEBUFFER,null),i.bindFramebuffer(i.DRAW_FRAMEBUFFER,null),i.bindFramebuffer(i.READ_FRAMEBUFFER,null),i.useProgram(null),i.lineWidth(1),i.scissor(0,0,i.canvas.width,i.canvas.height),i.viewport(0,0,i.canvas.width,i.canvas.height),h={},re=null,ue={},f={},d=new WeakMap,m=[],g=null,M=!1,p=null,c=null,b=null,y=null,E=null,I=null,R=null,A=new ke(0,0,0),C=0,x=!1,v=null,w=null,H=null,B=null,X=null,$e.set(0,0,i.canvas.width,i.canvas.height),q.set(0,0,i.canvas.width,i.canvas.height),s.reset(),o.reset(),a.reset()}return{buffers:{color:s,depth:o,stencil:a},enable:se,disable:be,bindFramebuffer:we,drawBuffers:Ie,useProgram:tt,setBlending:U,setMaterial:At,setFlipSided:Ne,setCullFace:Fe,setLineWidth:Ee,setPolygonOffset:Je,setScissorTest:Se,activeTexture:T,bindTexture:_,unbindTexture:N,compressedTexImage2D:Y,compressedTexImage3D:Z,texImage2D:de,texImage3D:ye,updateUBOMapping:Oe,uniformBlockBinding:Le,texStorage2D:ze,texStorage3D:J,texSubImage2D:W,texSubImage3D:ve,compressedTexSubImage2D:ae,compressedTexSubImage3D:he,scissor:Te,viewport:fe,reset:Ze}}function ca(i,e,t,n){const r=Qd(n);switch(t){case Ea:return i*e;case ba:return i*e;case Ta:return i*e*2;case Aa:return i*e/r.components*r.byteLength;case Qr:return i*e/r.components*r.byteLength;case wa:return i*e*2/r.components*r.byteLength;case es:return i*e*2/r.components*r.byteLength;case ya:return i*e*3/r.components*r.byteLength;case Bt:return i*e*4/r.components*r.byteLength;case ts:return i*e*4/r.components*r.byteLength;case li:case ci:return Math.floor((i+3)/4)*Math.floor((e+3)/4)*8;case ui:case hi:return Math.floor((i+3)/4)*Math.floor((e+3)/4)*16;case xr:case Sr:return Math.max(i,16)*Math.max(e,8)/4;case vr:case Mr:return Math.max(i,8)*Math.max(e,8)/2;case Er:case yr:return Math.floor((i+3)/4)*Math.floor((e+3)/4)*8;case br:return Math.floor((i+3)/4)*Math.floor((e+3)/4)*16;case Tr:return Math.floor((i+3)/4)*Math.floor((e+3)/4)*16;case Ar:return Math.floor((i+4)/5)*Math.floor((e+3)/4)*16;case wr:return Math.floor((i+4)/5)*Math.floor((e+4)/5)*16;case Rr:return Math.floor((i+5)/6)*Math.floor((e+4)/5)*16;case Cr:return Math.floor((i+5)/6)*Math.floor((e+5)/6)*16;case Pr:return Math.floor((i+7)/8)*Math.floor((e+4)/5)*16;case Lr:return Math.floor((i+7)/8)*Math.floor((e+5)/6)*16;case Dr:return Math.floor((i+7)/8)*Math.floor((e+7)/8)*16;case Ur:return Math.floor((i+9)/10)*Math.floor((e+4)/5)*16;case Ir:return Math.floor((i+9)/10)*Math.floor((e+5)/6)*16;case Nr:return Math.floor((i+9)/10)*Math.floor((e+7)/8)*16;case Fr:return Math.floor((i+9)/10)*Math.floor((e+9)/10)*16;case Or:return Math.floor((i+11)/12)*Math.floor((e+9)/10)*16;case Br:return Math.floor((i+11)/12)*Math.floor((e+11)/12)*16;case di:case zr:case Hr:return Math.ceil(i/4)*Math.ceil(e/4)*16;case Ra:case Gr:return Math.ceil(i/4)*Math.ceil(e/4)*8;case Vr:case kr:return Math.ceil(i/4)*Math.ceil(e/4)*16}throw new Error(`Unable to determine texture byte length for ${t} format.`)}function Qd(i){switch(i){case o0:case xa:return{byteLength:1,components:1};case Pn:case Ma:case Ln:return{byteLength:2,components:1};case jr:case Jr:return{byteLength:2,components:4};case z0:case Zr:case n0:return{byteLength:4,components:1};case Sa:return{byteLength:4,components:3}}throw new Error(`Unknown texture type ${i}.`)}function ef(i,e,t,n,r,s,o){const a=e.has("WEBGL_multisampled_render_to_texture")?e.get("WEBGL_multisampled_render_to_texture"):null,l=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),u=new Ke,h=new WeakMap;let f;const d=new WeakMap;let m=!1;try{m=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch{}function g(T,_){return m?new OffscreenCanvas(T,_):gi("canvas")}function M(T,_,N){let Y=1;const Z=Se(T);if((Z.width>N||Z.height>N)&&(Y=N/Math.max(Z.width,Z.height)),Y<1)if(typeof HTMLImageElement<"u"&&T instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&T instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&T instanceof ImageBitmap||typeof VideoFrame<"u"&&T instanceof VideoFrame){const W=Math.floor(Y*Z.width),ve=Math.floor(Y*Z.height);f===void 0&&(f=g(W,ve));const ae=_?g(W,ve):f;return ae.width=W,ae.height=ve,ae.getContext("2d").drawImage(T,0,0,W,ve),console.warn("THREE.WebGLRenderer: Texture has been resized from ("+Z.width+"x"+Z.height+") to ("+W+"x"+ve+")."),ae}else return"data"in T&&console.warn("THREE.WebGLRenderer: Image in DataTexture is too big ("+Z.width+"x"+Z.height+")."),T;return T}function p(T){return T.generateMipmaps}function c(T){i.generateMipmap(T)}function b(T){return T.isWebGLCubeRenderTarget?i.TEXTURE_CUBE_MAP:T.isWebGL3DRenderTarget?i.TEXTURE_3D:T.isWebGLArrayRenderTarget||T.isCompressedArrayTexture?i.TEXTURE_2D_ARRAY:i.TEXTURE_2D}function y(T,_,N,Y,Z=!1){if(T!==null){if(i[T]!==void 0)return i[T];console.warn("THREE.WebGLRenderer: Attempt to use non-existing WebGL internal format '"+T+"'")}let W=_;if(_===i.RED&&(N===i.FLOAT&&(W=i.R32F),N===i.HALF_FLOAT&&(W=i.R16F),N===i.UNSIGNED_BYTE&&(W=i.R8)),_===i.RED_INTEGER&&(N===i.UNSIGNED_BYTE&&(W=i.R8UI),N===i.UNSIGNED_SHORT&&(W=i.R16UI),N===i.UNSIGNED_INT&&(W=i.R32UI),N===i.BYTE&&(W=i.R8I),N===i.SHORT&&(W=i.R16I),N===i.INT&&(W=i.R32I)),_===i.RG&&(N===i.FLOAT&&(W=i.RG32F),N===i.HALF_FLOAT&&(W=i.RG16F),N===i.UNSIGNED_BYTE&&(W=i.RG8)),_===i.RG_INTEGER&&(N===i.UNSIGNED_BYTE&&(W=i.RG8UI),N===i.UNSIGNED_SHORT&&(W=i.RG16UI),N===i.UNSIGNED_INT&&(W=i.RG32UI),N===i.BYTE&&(W=i.RG8I),N===i.SHORT&&(W=i.RG16I),N===i.INT&&(W=i.RG32I)),_===i.RGB_INTEGER&&(N===i.UNSIGNED_BYTE&&(W=i.RGB8UI),N===i.UNSIGNED_SHORT&&(W=i.RGB16UI),N===i.UNSIGNED_INT&&(W=i.RGB32UI),N===i.BYTE&&(W=i.RGB8I),N===i.SHORT&&(W=i.RGB16I),N===i.INT&&(W=i.RGB32I)),_===i.RGBA_INTEGER&&(N===i.UNSIGNED_BYTE&&(W=i.RGBA8UI),N===i.UNSIGNED_SHORT&&(W=i.RGBA16UI),N===i.UNSIGNED_INT&&(W=i.RGBA32UI),N===i.BYTE&&(W=i.RGBA8I),N===i.SHORT&&(W=i.RGBA16I),N===i.INT&&(W=i.RGBA32I)),_===i.RGB&&N===i.UNSIGNED_INT_5_9_9_9_REV&&(W=i.RGB9_E5),_===i.RGBA){const ve=Z?Mi:He.getTransfer(Y);N===i.FLOAT&&(W=i.RGBA32F),N===i.HALF_FLOAT&&(W=i.RGBA16F),N===i.UNSIGNED_BYTE&&(W=ve===Ye?i.SRGB8_ALPHA8:i.RGBA8),N===i.UNSIGNED_SHORT_4_4_4_4&&(W=i.RGBA4),N===i.UNSIGNED_SHORT_5_5_5_1&&(W=i.RGB5_A1)}return(W===i.R16F||W===i.R32F||W===i.RG16F||W===i.RG32F||W===i.RGBA16F||W===i.RGBA32F)&&e.get("EXT_color_buffer_float"),W}function E(T,_){let N;return T?_===null||_===z0||_===dn?N=i.DEPTH24_STENCIL8:_===n0?N=i.DEPTH32F_STENCIL8:_===Pn&&(N=i.DEPTH24_STENCIL8,console.warn("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")):_===null||_===z0||_===dn?N=i.DEPTH_COMPONENT24:_===n0?N=i.DEPTH_COMPONENT32F:_===Pn&&(N=i.DEPTH_COMPONENT16),N}function I(T,_){return p(T)===!0||T.isFramebufferTexture&&T.minFilter!==zt&&T.minFilter!==Vt?Math.log2(Math.max(_.width,_.height))+1:T.mipmaps!==void 0&&T.mipmaps.length>0?T.mipmaps.length:T.isCompressedTexture&&Array.isArray(T.image)?_.mipmaps.length:1}function R(T){const _=T.target;_.removeEventListener("dispose",R),C(_),_.isVideoTexture&&h.delete(_)}function A(T){const _=T.target;_.removeEventListener("dispose",A),v(_)}function C(T){const _=n.get(T);if(_.__webglInit===void 0)return;const N=T.source,Y=d.get(N);if(Y){const Z=Y[_.__cacheKey];Z.usedTimes--,Z.usedTimes===0&&x(T),Object.keys(Y).length===0&&d.delete(N)}n.remove(T)}function x(T){const _=n.get(T);i.deleteTexture(_.__webglTexture);const N=T.source,Y=d.get(N);delete Y[_.__cacheKey],o.memory.textures--}function v(T){const _=n.get(T);if(T.depthTexture&&(T.depthTexture.dispose(),n.remove(T.depthTexture)),T.isWebGLCubeRenderTarget)for(let Y=0;Y<6;Y++){if(Array.isArray(_.__webglFramebuffer[Y]))for(let Z=0;Z<_.__webglFramebuffer[Y].length;Z++)i.deleteFramebuffer(_.__webglFramebuffer[Y][Z]);else i.deleteFramebuffer(_.__webglFramebuffer[Y]);_.__webglDepthbuffer&&i.deleteRenderbuffer(_.__webglDepthbuffer[Y])}else{if(Array.isArray(_.__webglFramebuffer))for(let Y=0;Y<_.__webglFramebuffer.length;Y++)i.deleteFramebuffer(_.__webglFramebuffer[Y]);else i.deleteFramebuffer(_.__webglFramebuffer);if(_.__webglDepthbuffer&&i.deleteRenderbuffer(_.__webglDepthbuffer),_.__webglMultisampledFramebuffer&&i.deleteFramebuffer(_.__webglMultisampledFramebuffer),_.__webglColorRenderbuffer)for(let Y=0;Y<_.__webglColorRenderbuffer.length;Y++)_.__webglColorRenderbuffer[Y]&&i.deleteRenderbuffer(_.__webglColorRenderbuffer[Y]);_.__webglDepthRenderbuffer&&i.deleteRenderbuffer(_.__webglDepthRenderbuffer)}const N=T.textures;for(let Y=0,Z=N.length;Y<Z;Y++){const W=n.get(N[Y]);W.__webglTexture&&(i.deleteTexture(W.__webglTexture),o.memory.textures--),n.remove(N[Y])}n.remove(T)}let w=0;function H(){w=0}function B(){const T=w;return T>=r.maxTextures&&console.warn("THREE.WebGLTextures: Trying to use "+T+" texture units while this GPU supports only "+r.maxTextures),w+=1,T}function X(T){const _=[];return _.push(T.wrapS),_.push(T.wrapT),_.push(T.wrapR||0),_.push(T.magFilter),_.push(T.minFilter),_.push(T.anisotropy),_.push(T.internalFormat),_.push(T.format),_.push(T.type),_.push(T.generateMipmaps),_.push(T.premultiplyAlpha),_.push(T.flipY),_.push(T.unpackAlignment),_.push(T.colorSpace),_.join()}function K(T,_){const N=n.get(T);if(T.isVideoTexture&&Ee(T),T.isRenderTargetTexture===!1&&T.version>0&&N.__version!==T.version){const Y=T.image;if(Y===null)console.warn("THREE.WebGLRenderer: Texture marked for update but no image data found.");else if(Y.complete===!1)console.warn("THREE.WebGLRenderer: Texture marked for update but image is incomplete");else{q(N,T,_);return}}t.bindTexture(i.TEXTURE_2D,N.__webglTexture,i.TEXTURE0+_)}function k(T,_){const N=n.get(T);if(T.version>0&&N.__version!==T.version){q(N,T,_);return}t.bindTexture(i.TEXTURE_2D_ARRAY,N.__webglTexture,i.TEXTURE0+_)}function j(T,_){const N=n.get(T);if(T.version>0&&N.__version!==T.version){q(N,T,_);return}t.bindTexture(i.TEXTURE_3D,N.__webglTexture,i.TEXTURE0+_)}function V(T,_){const N=n.get(T);if(T.version>0&&N.__version!==T.version){te(N,T,_);return}t.bindTexture(i.TEXTURE_CUBE_MAP,N.__webglTexture,i.TEXTURE0+_)}const re={[gr]:i.REPEAT,[F0]:i.CLAMP_TO_EDGE,[_r]:i.MIRRORED_REPEAT},ue={[zt]:i.NEAREST,[zo]:i.NEAREST_MIPMAP_NEAREST,[zn]:i.NEAREST_MIPMAP_LINEAR,[Vt]:i.LINEAR,[Ri]:i.LINEAR_MIPMAP_NEAREST,[O0]:i.LINEAR_MIPMAP_LINEAR},Me={[Wo]:i.NEVER,[Zo]:i.ALWAYS,[Xo]:i.LESS,[Ca]:i.LEQUAL,[qo]:i.EQUAL,[Ko]:i.GEQUAL,[Yo]:i.GREATER,[$o]:i.NOTEQUAL};function Ue(T,_){if(_.type===n0&&e.has("OES_texture_float_linear")===!1&&(_.magFilter===Vt||_.magFilter===Ri||_.magFilter===zn||_.magFilter===O0||_.minFilter===Vt||_.minFilter===Ri||_.minFilter===zn||_.minFilter===O0)&&console.warn("THREE.WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device."),i.texParameteri(T,i.TEXTURE_WRAP_S,re[_.wrapS]),i.texParameteri(T,i.TEXTURE_WRAP_T,re[_.wrapT]),(T===i.TEXTURE_3D||T===i.TEXTURE_2D_ARRAY)&&i.texParameteri(T,i.TEXTURE_WRAP_R,re[_.wrapR]),i.texParameteri(T,i.TEXTURE_MAG_FILTER,ue[_.magFilter]),i.texParameteri(T,i.TEXTURE_MIN_FILTER,ue[_.minFilter]),_.compareFunction&&(i.texParameteri(T,i.TEXTURE_COMPARE_MODE,i.COMPARE_REF_TO_TEXTURE),i.texParameteri(T,i.TEXTURE_COMPARE_FUNC,Me[_.compareFunction])),e.has("EXT_texture_filter_anisotropic")===!0){if(_.magFilter===zt||_.minFilter!==zn&&_.minFilter!==O0||_.type===n0&&e.has("OES_texture_float_linear")===!1)return;if(_.anisotropy>1||n.get(_).__currentAnisotropy){const N=e.get("EXT_texture_filter_anisotropic");i.texParameterf(T,N.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(_.anisotropy,r.getMaxAnisotropy())),n.get(_).__currentAnisotropy=_.anisotropy}}}function $e(T,_){let N=!1;T.__webglInit===void 0&&(T.__webglInit=!0,_.addEventListener("dispose",R));const Y=_.source;let Z=d.get(Y);Z===void 0&&(Z={},d.set(Y,Z));const W=X(_);if(W!==T.__cacheKey){Z[W]===void 0&&(Z[W]={texture:i.createTexture(),usedTimes:0},o.memory.textures++,N=!0),Z[W].usedTimes++;const ve=Z[T.__cacheKey];ve!==void 0&&(Z[T.__cacheKey].usedTimes--,ve.usedTimes===0&&x(_)),T.__cacheKey=W,T.__webglTexture=Z[W].texture}return N}function q(T,_,N){let Y=i.TEXTURE_2D;(_.isDataArrayTexture||_.isCompressedArrayTexture)&&(Y=i.TEXTURE_2D_ARRAY),_.isData3DTexture&&(Y=i.TEXTURE_3D);const Z=$e(T,_),W=_.source;t.bindTexture(Y,T.__webglTexture,i.TEXTURE0+N);const ve=n.get(W);if(W.version!==ve.__version||Z===!0){t.activeTexture(i.TEXTURE0+N);const ae=He.getPrimaries(He.workingColorSpace),he=_.colorSpace===x0?null:He.getPrimaries(_.colorSpace),ze=_.colorSpace===x0||ae===he?i.NONE:i.BROWSER_DEFAULT_WEBGL;i.pixelStorei(i.UNPACK_FLIP_Y_WEBGL,_.flipY),i.pixelStorei(i.UNPACK_PREMULTIPLY_ALPHA_WEBGL,_.premultiplyAlpha),i.pixelStorei(i.UNPACK_ALIGNMENT,_.unpackAlignment),i.pixelStorei(i.UNPACK_COLORSPACE_CONVERSION_WEBGL,ze);let J=M(_.image,!1,r.maxTextureSize);J=Je(_,J);const de=s.convert(_.format,_.colorSpace),ye=s.convert(_.type);let Te=y(_.internalFormat,de,ye,_.colorSpace,_.isVideoTexture);Ue(Y,_);let fe;const Oe=_.mipmaps,Le=_.isVideoTexture!==!0,Ze=ve.__version===void 0||Z===!0,P=W.dataReady,ie=I(_,J);if(_.isDepthTexture)Te=E(_.format===fn,_.type),Ze&&(Le?t.texStorage2D(i.TEXTURE_2D,1,Te,J.width,J.height):t.texImage2D(i.TEXTURE_2D,0,Te,J.width,J.height,0,de,ye,null));else if(_.isDataTexture)if(Oe.length>0){Le&&Ze&&t.texStorage2D(i.TEXTURE_2D,ie,Te,Oe[0].width,Oe[0].height);for(let G=0,$=Oe.length;G<$;G++)fe=Oe[G],Le?P&&t.texSubImage2D(i.TEXTURE_2D,G,0,0,fe.width,fe.height,de,ye,fe.data):t.texImage2D(i.TEXTURE_2D,G,Te,fe.width,fe.height,0,de,ye,fe.data);_.generateMipmaps=!1}else Le?(Ze&&t.texStorage2D(i.TEXTURE_2D,ie,Te,J.width,J.height),P&&t.texSubImage2D(i.TEXTURE_2D,0,0,0,J.width,J.height,de,ye,J.data)):t.texImage2D(i.TEXTURE_2D,0,Te,J.width,J.height,0,de,ye,J.data);else if(_.isCompressedTexture)if(_.isCompressedArrayTexture){Le&&Ze&&t.texStorage3D(i.TEXTURE_2D_ARRAY,ie,Te,Oe[0].width,Oe[0].height,J.depth);for(let G=0,$=Oe.length;G<$;G++)if(fe=Oe[G],_.format!==Bt)if(de!==null)if(Le){if(P)if(_.layerUpdates.size>0){const ce=ca(fe.width,fe.height,_.format,_.type);for(const oe of _.layerUpdates){const Re=fe.data.subarray(oe*ce/fe.data.BYTES_PER_ELEMENT,(oe+1)*ce/fe.data.BYTES_PER_ELEMENT);t.compressedTexSubImage3D(i.TEXTURE_2D_ARRAY,G,0,0,oe,fe.width,fe.height,1,de,Re)}_.clearLayerUpdates()}else t.compressedTexSubImage3D(i.TEXTURE_2D_ARRAY,G,0,0,0,fe.width,fe.height,J.depth,de,fe.data)}else t.compressedTexImage3D(i.TEXTURE_2D_ARRAY,G,Te,fe.width,fe.height,J.depth,0,fe.data,0,0);else console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else Le?P&&t.texSubImage3D(i.TEXTURE_2D_ARRAY,G,0,0,0,fe.width,fe.height,J.depth,de,ye,fe.data):t.texImage3D(i.TEXTURE_2D_ARRAY,G,Te,fe.width,fe.height,J.depth,0,de,ye,fe.data)}else{Le&&Ze&&t.texStorage2D(i.TEXTURE_2D,ie,Te,Oe[0].width,Oe[0].height);for(let G=0,$=Oe.length;G<$;G++)fe=Oe[G],_.format!==Bt?de!==null?Le?P&&t.compressedTexSubImage2D(i.TEXTURE_2D,G,0,0,fe.width,fe.height,de,fe.data):t.compressedTexImage2D(i.TEXTURE_2D,G,Te,fe.width,fe.height,0,fe.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()"):Le?P&&t.texSubImage2D(i.TEXTURE_2D,G,0,0,fe.width,fe.height,de,ye,fe.data):t.texImage2D(i.TEXTURE_2D,G,Te,fe.width,fe.height,0,de,ye,fe.data)}else if(_.isDataArrayTexture)if(Le){if(Ze&&t.texStorage3D(i.TEXTURE_2D_ARRAY,ie,Te,J.width,J.height,J.depth),P)if(_.layerUpdates.size>0){const G=ca(J.width,J.height,_.format,_.type);for(const $ of _.layerUpdates){const ce=J.data.subarray($*G/J.data.BYTES_PER_ELEMENT,($+1)*G/J.data.BYTES_PER_ELEMENT);t.texSubImage3D(i.TEXTURE_2D_ARRAY,0,0,0,$,J.width,J.height,1,de,ye,ce)}_.clearLayerUpdates()}else t.texSubImage3D(i.TEXTURE_2D_ARRAY,0,0,0,0,J.width,J.height,J.depth,de,ye,J.data)}else t.texImage3D(i.TEXTURE_2D_ARRAY,0,Te,J.width,J.height,J.depth,0,de,ye,J.data);else if(_.isData3DTexture)Le?(Ze&&t.texStorage3D(i.TEXTURE_3D,ie,Te,J.width,J.height,J.depth),P&&t.texSubImage3D(i.TEXTURE_3D,0,0,0,0,J.width,J.height,J.depth,de,ye,J.data)):t.texImage3D(i.TEXTURE_3D,0,Te,J.width,J.height,J.depth,0,de,ye,J.data);else if(_.isFramebufferTexture){if(Ze)if(Le)t.texStorage2D(i.TEXTURE_2D,ie,Te,J.width,J.height);else{let G=J.width,$=J.height;for(let ce=0;ce<ie;ce++)t.texImage2D(i.TEXTURE_2D,ce,Te,G,$,0,de,ye,null),G>>=1,$>>=1}}else if(Oe.length>0){if(Le&&Ze){const G=Se(Oe[0]);t.texStorage2D(i.TEXTURE_2D,ie,Te,G.width,G.height)}for(let G=0,$=Oe.length;G<$;G++)fe=Oe[G],Le?P&&t.texSubImage2D(i.TEXTURE_2D,G,0,0,de,ye,fe):t.texImage2D(i.TEXTURE_2D,G,Te,de,ye,fe);_.generateMipmaps=!1}else if(Le){if(Ze){const G=Se(J);t.texStorage2D(i.TEXTURE_2D,ie,Te,G.width,G.height)}P&&t.texSubImage2D(i.TEXTURE_2D,0,0,0,de,ye,J)}else t.texImage2D(i.TEXTURE_2D,0,Te,de,ye,J);p(_)&&c(Y),ve.__version=W.version,_.onUpdate&&_.onUpdate(_)}T.__version=_.version}function te(T,_,N){if(_.image.length!==6)return;const Y=$e(T,_),Z=_.source;t.bindTexture(i.TEXTURE_CUBE_MAP,T.__webglTexture,i.TEXTURE0+N);const W=n.get(Z);if(Z.version!==W.__version||Y===!0){t.activeTexture(i.TEXTURE0+N);const ve=He.getPrimaries(He.workingColorSpace),ae=_.colorSpace===x0?null:He.getPrimaries(_.colorSpace),he=_.colorSpace===x0||ve===ae?i.NONE:i.BROWSER_DEFAULT_WEBGL;i.pixelStorei(i.UNPACK_FLIP_Y_WEBGL,_.flipY),i.pixelStorei(i.UNPACK_PREMULTIPLY_ALPHA_WEBGL,_.premultiplyAlpha),i.pixelStorei(i.UNPACK_ALIGNMENT,_.unpackAlignment),i.pixelStorei(i.UNPACK_COLORSPACE_CONVERSION_WEBGL,he);const ze=_.isCompressedTexture||_.image[0].isCompressedTexture,J=_.image[0]&&_.image[0].isDataTexture,de=[];for(let $=0;$<6;$++)!ze&&!J?de[$]=M(_.image[$],!0,r.maxCubemapSize):de[$]=J?_.image[$].image:_.image[$],de[$]=Je(_,de[$]);const ye=de[0],Te=s.convert(_.format,_.colorSpace),fe=s.convert(_.type),Oe=y(_.internalFormat,Te,fe,_.colorSpace),Le=_.isVideoTexture!==!0,Ze=W.__version===void 0||Y===!0,P=Z.dataReady;let ie=I(_,ye);Ue(i.TEXTURE_CUBE_MAP,_);let G;if(ze){Le&&Ze&&t.texStorage2D(i.TEXTURE_CUBE_MAP,ie,Oe,ye.width,ye.height);for(let $=0;$<6;$++){G=de[$].mipmaps;for(let ce=0;ce<G.length;ce++){const oe=G[ce];_.format!==Bt?Te!==null?Le?P&&t.compressedTexSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,ce,0,0,oe.width,oe.height,Te,oe.data):t.compressedTexImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,ce,Oe,oe.width,oe.height,0,oe.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()"):Le?P&&t.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,ce,0,0,oe.width,oe.height,Te,fe,oe.data):t.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,ce,Oe,oe.width,oe.height,0,Te,fe,oe.data)}}}else{if(G=_.mipmaps,Le&&Ze){G.length>0&&ie++;const $=Se(de[0]);t.texStorage2D(i.TEXTURE_CUBE_MAP,ie,Oe,$.width,$.height)}for(let $=0;$<6;$++)if(J){Le?P&&t.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,0,0,0,de[$].width,de[$].height,Te,fe,de[$].data):t.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,0,Oe,de[$].width,de[$].height,0,Te,fe,de[$].data);for(let ce=0;ce<G.length;ce++){const Re=G[ce].image[$].image;Le?P&&t.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,ce+1,0,0,Re.width,Re.height,Te,fe,Re.data):t.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,ce+1,Oe,Re.width,Re.height,0,Te,fe,Re.data)}}else{Le?P&&t.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,0,0,0,Te,fe,de[$]):t.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,0,Oe,Te,fe,de[$]);for(let ce=0;ce<G.length;ce++){const oe=G[ce];Le?P&&t.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,ce+1,0,0,Te,fe,oe.image[$]):t.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+$,ce+1,Oe,Te,fe,oe.image[$])}}}p(_)&&c(i.TEXTURE_CUBE_MAP),W.__version=Z.version,_.onUpdate&&_.onUpdate(_)}T.__version=_.version}function _e(T,_,N,Y,Z,W){const ve=s.convert(N.format,N.colorSpace),ae=s.convert(N.type),he=y(N.internalFormat,ve,ae,N.colorSpace),ze=n.get(_),J=n.get(N);if(J.__renderTarget=_,!ze.__hasExternalTextures){const de=Math.max(1,_.width>>W),ye=Math.max(1,_.height>>W);Z===i.TEXTURE_3D||Z===i.TEXTURE_2D_ARRAY?t.texImage3D(Z,W,he,de,ye,_.depth,0,ve,ae,null):t.texImage2D(Z,W,he,de,ye,0,ve,ae,null)}t.bindFramebuffer(i.FRAMEBUFFER,T),Fe(_)?a.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,Y,Z,J.__webglTexture,0,Ne(_)):(Z===i.TEXTURE_2D||Z>=i.TEXTURE_CUBE_MAP_POSITIVE_X&&Z<=i.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&i.framebufferTexture2D(i.FRAMEBUFFER,Y,Z,J.__webglTexture,W),t.bindFramebuffer(i.FRAMEBUFFER,null)}function se(T,_,N){if(i.bindRenderbuffer(i.RENDERBUFFER,T),_.depthBuffer){const Y=_.depthTexture,Z=Y&&Y.isDepthTexture?Y.type:null,W=E(_.stencilBuffer,Z),ve=_.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,ae=Ne(_);Fe(_)?a.renderbufferStorageMultisampleEXT(i.RENDERBUFFER,ae,W,_.width,_.height):N?i.renderbufferStorageMultisample(i.RENDERBUFFER,ae,W,_.width,_.height):i.renderbufferStorage(i.RENDERBUFFER,W,_.width,_.height),i.framebufferRenderbuffer(i.FRAMEBUFFER,ve,i.RENDERBUFFER,T)}else{const Y=_.textures;for(let Z=0;Z<Y.length;Z++){const W=Y[Z],ve=s.convert(W.format,W.colorSpace),ae=s.convert(W.type),he=y(W.internalFormat,ve,ae,W.colorSpace),ze=Ne(_);N&&Fe(_)===!1?i.renderbufferStorageMultisample(i.RENDERBUFFER,ze,he,_.width,_.height):Fe(_)?a.renderbufferStorageMultisampleEXT(i.RENDERBUFFER,ze,he,_.width,_.height):i.renderbufferStorage(i.RENDERBUFFER,he,_.width,_.height)}}i.bindRenderbuffer(i.RENDERBUFFER,null)}function be(T,_){if(_&&_.isWebGLCubeRenderTarget)throw new Error("Depth Texture with cube render targets is not supported");if(t.bindFramebuffer(i.FRAMEBUFFER,T),!(_.depthTexture&&_.depthTexture.isDepthTexture))throw new Error("renderTarget.depthTexture must be an instance of THREE.DepthTexture");const Y=n.get(_.depthTexture);Y.__renderTarget=_,(!Y.__webglTexture||_.depthTexture.image.width!==_.width||_.depthTexture.image.height!==_.height)&&(_.depthTexture.image.width=_.width,_.depthTexture.image.height=_.height,_.depthTexture.needsUpdate=!0),K(_.depthTexture,0);const Z=Y.__webglTexture,W=Ne(_);if(_.depthTexture.format===on)Fe(_)?a.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,i.DEPTH_ATTACHMENT,i.TEXTURE_2D,Z,0,W):i.framebufferTexture2D(i.FRAMEBUFFER,i.DEPTH_ATTACHMENT,i.TEXTURE_2D,Z,0);else if(_.depthTexture.format===fn)Fe(_)?a.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,i.DEPTH_STENCIL_ATTACHMENT,i.TEXTURE_2D,Z,0,W):i.framebufferTexture2D(i.FRAMEBUFFER,i.DEPTH_STENCIL_ATTACHMENT,i.TEXTURE_2D,Z,0);else throw new Error("Unknown depthTexture format")}function we(T){const _=n.get(T),N=T.isWebGLCubeRenderTarget===!0;if(_.__boundDepthTexture!==T.depthTexture){const Y=T.depthTexture;if(_.__depthDisposeCallback&&_.__depthDisposeCallback(),Y){const Z=()=>{delete _.__boundDepthTexture,delete _.__depthDisposeCallback,Y.removeEventListener("dispose",Z)};Y.addEventListener("dispose",Z),_.__depthDisposeCallback=Z}_.__boundDepthTexture=Y}if(T.depthTexture&&!_.__autoAllocateDepthBuffer){if(N)throw new Error("target.depthTexture not supported in Cube render targets");be(_.__webglFramebuffer,T)}else if(N){_.__webglDepthbuffer=[];for(let Y=0;Y<6;Y++)if(t.bindFramebuffer(i.FRAMEBUFFER,_.__webglFramebuffer[Y]),_.__webglDepthbuffer[Y]===void 0)_.__webglDepthbuffer[Y]=i.createRenderbuffer(),se(_.__webglDepthbuffer[Y],T,!1);else{const Z=T.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,W=_.__webglDepthbuffer[Y];i.bindRenderbuffer(i.RENDERBUFFER,W),i.framebufferRenderbuffer(i.FRAMEBUFFER,Z,i.RENDERBUFFER,W)}}else if(t.bindFramebuffer(i.FRAMEBUFFER,_.__webglFramebuffer),_.__webglDepthbuffer===void 0)_.__webglDepthbuffer=i.createRenderbuffer(),se(_.__webglDepthbuffer,T,!1);else{const Y=T.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,Z=_.__webglDepthbuffer;i.bindRenderbuffer(i.RENDERBUFFER,Z),i.framebufferRenderbuffer(i.FRAMEBUFFER,Y,i.RENDERBUFFER,Z)}t.bindFramebuffer(i.FRAMEBUFFER,null)}function Ie(T,_,N){const Y=n.get(T);_!==void 0&&_e(Y.__webglFramebuffer,T,T.texture,i.COLOR_ATTACHMENT0,i.TEXTURE_2D,0),N!==void 0&&we(T)}function tt(T){const _=T.texture,N=n.get(T),Y=n.get(_);T.addEventListener("dispose",A);const Z=T.textures,W=T.isWebGLCubeRenderTarget===!0,ve=Z.length>1;if(ve||(Y.__webglTexture===void 0&&(Y.__webglTexture=i.createTexture()),Y.__version=_.version,o.memory.textures++),W){N.__webglFramebuffer=[];for(let ae=0;ae<6;ae++)if(_.mipmaps&&_.mipmaps.length>0){N.__webglFramebuffer[ae]=[];for(let he=0;he<_.mipmaps.length;he++)N.__webglFramebuffer[ae][he]=i.createFramebuffer()}else N.__webglFramebuffer[ae]=i.createFramebuffer()}else{if(_.mipmaps&&_.mipmaps.length>0){N.__webglFramebuffer=[];for(let ae=0;ae<_.mipmaps.length;ae++)N.__webglFramebuffer[ae]=i.createFramebuffer()}else N.__webglFramebuffer=i.createFramebuffer();if(ve)for(let ae=0,he=Z.length;ae<he;ae++){const ze=n.get(Z[ae]);ze.__webglTexture===void 0&&(ze.__webglTexture=i.createTexture(),o.memory.textures++)}if(T.samples>0&&Fe(T)===!1){N.__webglMultisampledFramebuffer=i.createFramebuffer(),N.__webglColorRenderbuffer=[],t.bindFramebuffer(i.FRAMEBUFFER,N.__webglMultisampledFramebuffer);for(let ae=0;ae<Z.length;ae++){const he=Z[ae];N.__webglColorRenderbuffer[ae]=i.createRenderbuffer(),i.bindRenderbuffer(i.RENDERBUFFER,N.__webglColorRenderbuffer[ae]);const ze=s.convert(he.format,he.colorSpace),J=s.convert(he.type),de=y(he.internalFormat,ze,J,he.colorSpace,T.isXRRenderTarget===!0),ye=Ne(T);i.renderbufferStorageMultisample(i.RENDERBUFFER,ye,de,T.width,T.height),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+ae,i.RENDERBUFFER,N.__webglColorRenderbuffer[ae])}i.bindRenderbuffer(i.RENDERBUFFER,null),T.depthBuffer&&(N.__webglDepthRenderbuffer=i.createRenderbuffer(),se(N.__webglDepthRenderbuffer,T,!0)),t.bindFramebuffer(i.FRAMEBUFFER,null)}}if(W){t.bindTexture(i.TEXTURE_CUBE_MAP,Y.__webglTexture),Ue(i.TEXTURE_CUBE_MAP,_);for(let ae=0;ae<6;ae++)if(_.mipmaps&&_.mipmaps.length>0)for(let he=0;he<_.mipmaps.length;he++)_e(N.__webglFramebuffer[ae][he],T,_,i.COLOR_ATTACHMENT0,i.TEXTURE_CUBE_MAP_POSITIVE_X+ae,he);else _e(N.__webglFramebuffer[ae],T,_,i.COLOR_ATTACHMENT0,i.TEXTURE_CUBE_MAP_POSITIVE_X+ae,0);p(_)&&c(i.TEXTURE_CUBE_MAP),t.unbindTexture()}else if(ve){for(let ae=0,he=Z.length;ae<he;ae++){const ze=Z[ae],J=n.get(ze);t.bindTexture(i.TEXTURE_2D,J.__webglTexture),Ue(i.TEXTURE_2D,ze),_e(N.__webglFramebuffer,T,ze,i.COLOR_ATTACHMENT0+ae,i.TEXTURE_2D,0),p(ze)&&c(i.TEXTURE_2D)}t.unbindTexture()}else{let ae=i.TEXTURE_2D;if((T.isWebGL3DRenderTarget||T.isWebGLArrayRenderTarget)&&(ae=T.isWebGL3DRenderTarget?i.TEXTURE_3D:i.TEXTURE_2D_ARRAY),t.bindTexture(ae,Y.__webglTexture),Ue(ae,_),_.mipmaps&&_.mipmaps.length>0)for(let he=0;he<_.mipmaps.length;he++)_e(N.__webglFramebuffer[he],T,_,i.COLOR_ATTACHMENT0,ae,he);else _e(N.__webglFramebuffer,T,_,i.COLOR_ATTACHMENT0,ae,0);p(_)&&c(ae),t.unbindTexture()}T.depthBuffer&&we(T)}function Be(T){const _=T.textures;for(let N=0,Y=_.length;N<Y;N++){const Z=_[N];if(p(Z)){const W=b(T),ve=n.get(Z).__webglTexture;t.bindTexture(W,ve),c(W),t.unbindTexture()}}}const it=[],U=[];function At(T){if(T.samples>0){if(Fe(T)===!1){const _=T.textures,N=T.width,Y=T.height;let Z=i.COLOR_BUFFER_BIT;const W=T.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,ve=n.get(T),ae=_.length>1;if(ae)for(let he=0;he<_.length;he++)t.bindFramebuffer(i.FRAMEBUFFER,ve.__webglMultisampledFramebuffer),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+he,i.RENDERBUFFER,null),t.bindFramebuffer(i.FRAMEBUFFER,ve.__webglFramebuffer),i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0+he,i.TEXTURE_2D,null,0);t.bindFramebuffer(i.READ_FRAMEBUFFER,ve.__webglMultisampledFramebuffer),t.bindFramebuffer(i.DRAW_FRAMEBUFFER,ve.__webglFramebuffer);for(let he=0;he<_.length;he++){if(T.resolveDepthBuffer&&(T.depthBuffer&&(Z|=i.DEPTH_BUFFER_BIT),T.stencilBuffer&&T.resolveStencilBuffer&&(Z|=i.STENCIL_BUFFER_BIT)),ae){i.framebufferRenderbuffer(i.READ_FRAMEBUFFER,i.COLOR_ATTACHMENT0,i.RENDERBUFFER,ve.__webglColorRenderbuffer[he]);const ze=n.get(_[he]).__webglTexture;i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0,i.TEXTURE_2D,ze,0)}i.blitFramebuffer(0,0,N,Y,0,0,N,Y,Z,i.NEAREST),l===!0&&(it.length=0,U.length=0,it.push(i.COLOR_ATTACHMENT0+he),T.depthBuffer&&T.resolveDepthBuffer===!1&&(it.push(W),U.push(W),i.invalidateFramebuffer(i.DRAW_FRAMEBUFFER,U)),i.invalidateFramebuffer(i.READ_FRAMEBUFFER,it))}if(t.bindFramebuffer(i.READ_FRAMEBUFFER,null),t.bindFramebuffer(i.DRAW_FRAMEBUFFER,null),ae)for(let he=0;he<_.length;he++){t.bindFramebuffer(i.FRAMEBUFFER,ve.__webglMultisampledFramebuffer),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+he,i.RENDERBUFFER,ve.__webglColorRenderbuffer[he]);const ze=n.get(_[he]).__webglTexture;t.bindFramebuffer(i.FRAMEBUFFER,ve.__webglFramebuffer),i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0+he,i.TEXTURE_2D,ze,0)}t.bindFramebuffer(i.DRAW_FRAMEBUFFER,ve.__webglMultisampledFramebuffer)}else if(T.depthBuffer&&T.resolveDepthBuffer===!1&&l){const _=T.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT;i.invalidateFramebuffer(i.DRAW_FRAMEBUFFER,[_])}}}function Ne(T){return Math.min(r.maxSamples,T.samples)}function Fe(T){const _=n.get(T);return T.samples>0&&e.has("WEBGL_multisampled_render_to_texture")===!0&&_.__useRenderToTexture!==!1}function Ee(T){const _=o.render.frame;h.get(T)!==_&&(h.set(T,_),T.update())}function Je(T,_){const N=T.colorSpace,Y=T.format,Z=T.type;return T.isCompressedTexture===!0||T.isVideoTexture===!0||N!==mn&&N!==x0&&(He.getTransfer(N)===Ye?(Y!==Bt||Z!==o0)&&console.warn("THREE.WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType."):console.error("THREE.WebGLTextures: Unsupported texture color space:",N)),_}function Se(T){return typeof HTMLImageElement<"u"&&T instanceof HTMLImageElement?(u.width=T.naturalWidth||T.width,u.height=T.naturalHeight||T.height):typeof VideoFrame<"u"&&T instanceof VideoFrame?(u.width=T.displayWidth,u.height=T.displayHeight):(u.width=T.width,u.height=T.height),u}this.allocateTextureUnit=B,this.resetTextureUnits=H,this.setTexture2D=K,this.setTexture2DArray=k,this.setTexture3D=j,this.setTextureCube=V,this.rebindTextures=Ie,this.setupRenderTarget=tt,this.updateRenderTargetMipmap=Be,this.updateMultisampleRenderTarget=At,this.setupDepthRenderbuffer=we,this.setupFrameBufferTexture=_e,this.useMultisampledRTT=Fe}function tf(i,e){function t(n,r=x0){let s;const o=He.getTransfer(r);if(n===o0)return i.UNSIGNED_BYTE;if(n===jr)return i.UNSIGNED_SHORT_4_4_4_4;if(n===Jr)return i.UNSIGNED_SHORT_5_5_5_1;if(n===Sa)return i.UNSIGNED_INT_5_9_9_9_REV;if(n===xa)return i.BYTE;if(n===Ma)return i.SHORT;if(n===Pn)return i.UNSIGNED_SHORT;if(n===Zr)return i.INT;if(n===z0)return i.UNSIGNED_INT;if(n===n0)return i.FLOAT;if(n===Ln)return i.HALF_FLOAT;if(n===Ea)return i.ALPHA;if(n===ya)return i.RGB;if(n===Bt)return i.RGBA;if(n===ba)return i.LUMINANCE;if(n===Ta)return i.LUMINANCE_ALPHA;if(n===on)return i.DEPTH_COMPONENT;if(n===fn)return i.DEPTH_STENCIL;if(n===Aa)return i.RED;if(n===Qr)return i.RED_INTEGER;if(n===wa)return i.RG;if(n===es)return i.RG_INTEGER;if(n===ts)return i.RGBA_INTEGER;if(n===li||n===ci||n===ui||n===hi)if(o===Ye)if(s=e.get("WEBGL_compressed_texture_s3tc_srgb"),s!==null){if(n===li)return s.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(n===ci)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(n===ui)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(n===hi)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null;else if(s=e.get("WEBGL_compressed_texture_s3tc"),s!==null){if(n===li)return s.COMPRESSED_RGB_S3TC_DXT1_EXT;if(n===ci)return s.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(n===ui)return s.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(n===hi)return s.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null;if(n===vr||n===xr||n===Mr||n===Sr)if(s=e.get("WEBGL_compressed_texture_pvrtc"),s!==null){if(n===vr)return s.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(n===xr)return s.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(n===Mr)return s.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(n===Sr)return s.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null;if(n===Er||n===yr||n===br)if(s=e.get("WEBGL_compressed_texture_etc"),s!==null){if(n===Er||n===yr)return o===Ye?s.COMPRESSED_SRGB8_ETC2:s.COMPRESSED_RGB8_ETC2;if(n===br)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:s.COMPRESSED_RGBA8_ETC2_EAC}else return null;if(n===Tr||n===Ar||n===wr||n===Rr||n===Cr||n===Pr||n===Lr||n===Dr||n===Ur||n===Ir||n===Nr||n===Fr||n===Or||n===Br)if(s=e.get("WEBGL_compressed_texture_astc"),s!==null){if(n===Tr)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:s.COMPRESSED_RGBA_ASTC_4x4_KHR;if(n===Ar)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:s.COMPRESSED_RGBA_ASTC_5x4_KHR;if(n===wr)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:s.COMPRESSED_RGBA_ASTC_5x5_KHR;if(n===Rr)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:s.COMPRESSED_RGBA_ASTC_6x5_KHR;if(n===Cr)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:s.COMPRESSED_RGBA_ASTC_6x6_KHR;if(n===Pr)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:s.COMPRESSED_RGBA_ASTC_8x5_KHR;if(n===Lr)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:s.COMPRESSED_RGBA_ASTC_8x6_KHR;if(n===Dr)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:s.COMPRESSED_RGBA_ASTC_8x8_KHR;if(n===Ur)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:s.COMPRESSED_RGBA_ASTC_10x5_KHR;if(n===Ir)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:s.COMPRESSED_RGBA_ASTC_10x6_KHR;if(n===Nr)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:s.COMPRESSED_RGBA_ASTC_10x8_KHR;if(n===Fr)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:s.COMPRESSED_RGBA_ASTC_10x10_KHR;if(n===Or)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:s.COMPRESSED_RGBA_ASTC_12x10_KHR;if(n===Br)return o===Ye?s.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:s.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null;if(n===di||n===zr||n===Hr)if(s=e.get("EXT_texture_compression_bptc"),s!==null){if(n===di)return o===Ye?s.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:s.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(n===zr)return s.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(n===Hr)return s.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null;if(n===Ra||n===Gr||n===Vr||n===kr)if(s=e.get("EXT_texture_compression_rgtc"),s!==null){if(n===di)return s.COMPRESSED_RED_RGTC1_EXT;if(n===Gr)return s.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(n===Vr)return s.COMPRESSED_RED_GREEN_RGTC2_EXT;if(n===kr)return s.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null;return n===dn?i.UNSIGNED_INT_24_8:i[n]!==void 0?i[n]:null}return{convert:t}}class nf extends Tt{constructor(e=[]){super(),this.isArrayCamera=!0,this.cameras=e}}class Cn extends St{constructor(){super(),this.isGroup=!0,this.type="Group"}}const rf={type:"move"};class ir{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new Cn,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new Cn,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new F,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new F),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new Cn,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new F,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new F),this._grip}dispatchEvent(e){return this._targetRay!==null&&this._targetRay.dispatchEvent(e),this._grip!==null&&this._grip.dispatchEvent(e),this._hand!==null&&this._hand.dispatchEvent(e),this}connect(e){if(e&&e.hand){const t=this._hand;if(t)for(const n of e.hand.values())this._getHandJoint(t,n)}return this.dispatchEvent({type:"connected",data:e}),this}disconnect(e){return this.dispatchEvent({type:"disconnected",data:e}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(e,t,n){let r=null,s=null,o=null;const a=this._targetRay,l=this._grip,u=this._hand;if(e&&t.session.visibilityState!=="visible-blurred"){if(u&&e.hand){o=!0;for(const M of e.hand.values()){const p=t.getJointPose(M,n),c=this._getHandJoint(u,M);p!==null&&(c.matrix.fromArray(p.transform.matrix),c.matrix.decompose(c.position,c.rotation,c.scale),c.matrixWorldNeedsUpdate=!0,c.jointRadius=p.radius),c.visible=p!==null}const h=u.joints["index-finger-tip"],f=u.joints["thumb-tip"],d=h.position.distanceTo(f.position),m=.02,g=.005;u.inputState.pinching&&d>m+g?(u.inputState.pinching=!1,this.dispatchEvent({type:"pinchend",handedness:e.handedness,target:this})):!u.inputState.pinching&&d<=m-g&&(u.inputState.pinching=!0,this.dispatchEvent({type:"pinchstart",handedness:e.handedness,target:this}))}else l!==null&&e.gripSpace&&(s=t.getPose(e.gripSpace,n),s!==null&&(l.matrix.fromArray(s.transform.matrix),l.matrix.decompose(l.position,l.rotation,l.scale),l.matrixWorldNeedsUpdate=!0,s.linearVelocity?(l.hasLinearVelocity=!0,l.linearVelocity.copy(s.linearVelocity)):l.hasLinearVelocity=!1,s.angularVelocity?(l.hasAngularVelocity=!0,l.angularVelocity.copy(s.angularVelocity)):l.hasAngularVelocity=!1));a!==null&&(r=t.getPose(e.targetRaySpace,n),r===null&&s!==null&&(r=s),r!==null&&(a.matrix.fromArray(r.transform.matrix),a.matrix.decompose(a.position,a.rotation,a.scale),a.matrixWorldNeedsUpdate=!0,r.linearVelocity?(a.hasLinearVelocity=!0,a.linearVelocity.copy(r.linearVelocity)):a.hasLinearVelocity=!1,r.angularVelocity?(a.hasAngularVelocity=!0,a.angularVelocity.copy(r.angularVelocity)):a.hasAngularVelocity=!1,this.dispatchEvent(rf)))}return a!==null&&(a.visible=r!==null),l!==null&&(l.visible=s!==null),u!==null&&(u.visible=o!==null),this}_getHandJoint(e,t){if(e.joints[t.jointName]===void 0){const n=new Cn;n.matrixAutoUpdate=!1,n.visible=!1,e.joints[t.jointName]=n,e.add(n)}return e.joints[t.jointName]}}const sf=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,af=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`;class of{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(e,t,n){if(this.texture===null){const r=new Mt,s=e.properties.get(r);s.__webglTexture=t.texture,(t.depthNear!=n.depthNear||t.depthFar!=n.depthFar)&&(this.depthNear=t.depthNear,this.depthFar=t.depthFar),this.texture=r}}getMesh(e){if(this.texture!==null&&this.mesh===null){const t=e.cameras[0].viewport,n=new Wt({vertexShader:sf,fragmentShader:af,uniforms:{depthColor:{value:this.texture},depthWidth:{value:t.z},depthHeight:{value:t.w}}});this.mesh=new r0(new Ei(20,20),n)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}}class lf extends gn{constructor(e,t){super();const n=this;let r=null,s=1,o=null,a="local-floor",l=1,u=null,h=null,f=null,d=null,m=null,g=null;const M=new of,p=t.getContextAttributes();let c=null,b=null;const y=[],E=[],I=new Ke;let R=null;const A=new Tt;A.viewport=new rt;const C=new Tt;C.viewport=new rt;const x=[A,C],v=new nf;let w=null,H=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(q){let te=y[q];return te===void 0&&(te=new ir,y[q]=te),te.getTargetRaySpace()},this.getControllerGrip=function(q){let te=y[q];return te===void 0&&(te=new ir,y[q]=te),te.getGripSpace()},this.getHand=function(q){let te=y[q];return te===void 0&&(te=new ir,y[q]=te),te.getHandSpace()};function B(q){const te=E.indexOf(q.inputSource);if(te===-1)return;const _e=y[te];_e!==void 0&&(_e.update(q.inputSource,q.frame,u||o),_e.dispatchEvent({type:q.type,data:q.inputSource}))}function X(){r.removeEventListener("select",B),r.removeEventListener("selectstart",B),r.removeEventListener("selectend",B),r.removeEventListener("squeeze",B),r.removeEventListener("squeezestart",B),r.removeEventListener("squeezeend",B),r.removeEventListener("end",X),r.removeEventListener("inputsourceschange",K);for(let q=0;q<y.length;q++){const te=E[q];te!==null&&(E[q]=null,y[q].disconnect(te))}w=null,H=null,M.reset(),e.setRenderTarget(c),m=null,d=null,f=null,r=null,b=null,$e.stop(),n.isPresenting=!1,e.setPixelRatio(R),e.setSize(I.width,I.height,!1),n.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(q){s=q,n.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change framebuffer scale while presenting.")},this.setReferenceSpaceType=function(q){a=q,n.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change reference space type while presenting.")},this.getReferenceSpace=function(){return u||o},this.setReferenceSpace=function(q){u=q},this.getBaseLayer=function(){return d!==null?d:m},this.getBinding=function(){return f},this.getFrame=function(){return g},this.getSession=function(){return r},this.setSession=async function(q){if(r=q,r!==null){if(c=e.getRenderTarget(),r.addEventListener("select",B),r.addEventListener("selectstart",B),r.addEventListener("selectend",B),r.addEventListener("squeeze",B),r.addEventListener("squeezestart",B),r.addEventListener("squeezeend",B),r.addEventListener("end",X),r.addEventListener("inputsourceschange",K),p.xrCompatible!==!0&&await t.makeXRCompatible(),R=e.getPixelRatio(),e.getSize(I),r.renderState.layers===void 0){const te={antialias:p.antialias,alpha:!0,depth:p.depth,stencil:p.stencil,framebufferScaleFactor:s};m=new XRWebGLLayer(r,t,te),r.updateRenderState({baseLayer:m}),e.setPixelRatio(1),e.setSize(m.framebufferWidth,m.framebufferHeight,!1),b=new H0(m.framebufferWidth,m.framebufferHeight,{format:Bt,type:o0,colorSpace:e.outputColorSpace,stencilBuffer:p.stencil})}else{let te=null,_e=null,se=null;p.depth&&(se=p.stencil?t.DEPTH24_STENCIL8:t.DEPTH_COMPONENT24,te=p.stencil?fn:on,_e=p.stencil?dn:z0);const be={colorFormat:t.RGBA8,depthFormat:se,scaleFactor:s};f=new XRWebGLBinding(r,t),d=f.createProjectionLayer(be),r.updateRenderState({layers:[d]}),e.setPixelRatio(1),e.setSize(d.textureWidth,d.textureHeight,!1),b=new H0(d.textureWidth,d.textureHeight,{format:Bt,type:o0,depthTexture:new Wa(d.textureWidth,d.textureHeight,_e,void 0,void 0,void 0,void 0,void 0,void 0,te),stencilBuffer:p.stencil,colorSpace:e.outputColorSpace,samples:p.antialias?4:0,resolveDepthBuffer:d.ignoreDepthValues===!1})}b.isXRRenderTarget=!0,this.setFoveation(l),u=null,o=await r.requestReferenceSpace(a),$e.setContext(r),$e.start(),n.isPresenting=!0,n.dispatchEvent({type:"sessionstart"})}},this.getEnvironmentBlendMode=function(){if(r!==null)return r.environmentBlendMode},this.getDepthTexture=function(){return M.getDepthTexture()};function K(q){for(let te=0;te<q.removed.length;te++){const _e=q.removed[te],se=E.indexOf(_e);se>=0&&(E[se]=null,y[se].disconnect(_e))}for(let te=0;te<q.added.length;te++){const _e=q.added[te];let se=E.indexOf(_e);if(se===-1){for(let we=0;we<y.length;we++)if(we>=E.length){E.push(_e),se=we;break}else if(E[we]===null){E[we]=_e,se=we;break}if(se===-1)break}const be=y[se];be&&be.connect(_e)}}const k=new F,j=new F;function V(q,te,_e){k.setFromMatrixPosition(te.matrixWorld),j.setFromMatrixPosition(_e.matrixWorld);const se=k.distanceTo(j),be=te.projectionMatrix.elements,we=_e.projectionMatrix.elements,Ie=be[14]/(be[10]-1),tt=be[14]/(be[10]+1),Be=(be[9]+1)/be[5],it=(be[9]-1)/be[5],U=(be[8]-1)/be[0],At=(we[8]+1)/we[0],Ne=Ie*U,Fe=Ie*At,Ee=se/(-U+At),Je=Ee*-U;if(te.matrixWorld.decompose(q.position,q.quaternion,q.scale),q.translateX(Je),q.translateZ(Ee),q.matrixWorld.compose(q.position,q.quaternion,q.scale),q.matrixWorldInverse.copy(q.matrixWorld).invert(),be[10]===-1)q.projectionMatrix.copy(te.projectionMatrix),q.projectionMatrixInverse.copy(te.projectionMatrixInverse);else{const Se=Ie+Ee,T=tt+Ee,_=Ne-Je,N=Fe+(se-Je),Y=Be*tt/T*Se,Z=it*tt/T*Se;q.projectionMatrix.makePerspective(_,N,Y,Z,Se,T),q.projectionMatrixInverse.copy(q.projectionMatrix).invert()}}function re(q,te){te===null?q.matrixWorld.copy(q.matrix):q.matrixWorld.multiplyMatrices(te.matrixWorld,q.matrix),q.matrixWorldInverse.copy(q.matrixWorld).invert()}this.updateCamera=function(q){if(r===null)return;let te=q.near,_e=q.far;M.texture!==null&&(M.depthNear>0&&(te=M.depthNear),M.depthFar>0&&(_e=M.depthFar)),v.near=C.near=A.near=te,v.far=C.far=A.far=_e,(w!==v.near||H!==v.far)&&(r.updateRenderState({depthNear:v.near,depthFar:v.far}),w=v.near,H=v.far),A.layers.mask=q.layers.mask|2,C.layers.mask=q.layers.mask|4,v.layers.mask=A.layers.mask|C.layers.mask;const se=q.parent,be=v.cameras;re(v,se);for(let we=0;we<be.length;we++)re(be[we],se);be.length===2?V(v,A,C):v.projectionMatrix.copy(A.projectionMatrix),ue(q,v,se)};function ue(q,te,_e){_e===null?q.matrix.copy(te.matrixWorld):(q.matrix.copy(_e.matrixWorld),q.matrix.invert(),q.matrix.multiply(te.matrixWorld)),q.matrix.decompose(q.position,q.quaternion,q.scale),q.updateMatrixWorld(!0),q.projectionMatrix.copy(te.projectionMatrix),q.projectionMatrixInverse.copy(te.projectionMatrixInverse),q.isPerspectiveCamera&&(q.fov=Wr*2*Math.atan(1/q.projectionMatrix.elements[5]),q.zoom=1)}this.getCamera=function(){return v},this.getFoveation=function(){if(!(d===null&&m===null))return l},this.setFoveation=function(q){l=q,d!==null&&(d.fixedFoveation=q),m!==null&&m.fixedFoveation!==void 0&&(m.fixedFoveation=q)},this.hasDepthSensing=function(){return M.texture!==null},this.getDepthSensingMesh=function(){return M.getMesh(v)};let Me=null;function Ue(q,te){if(h=te.getViewerPose(u||o),g=te,h!==null){const _e=h.views;m!==null&&(e.setRenderTargetFramebuffer(b,m.framebuffer),e.setRenderTarget(b));let se=!1;_e.length!==v.cameras.length&&(v.cameras.length=0,se=!0);for(let we=0;we<_e.length;we++){const Ie=_e[we];let tt=null;if(m!==null)tt=m.getViewport(Ie);else{const it=f.getViewSubImage(d,Ie);tt=it.viewport,we===0&&(e.setRenderTargetTextures(b,it.colorTexture,d.ignoreDepthValues?void 0:it.depthStencilTexture),e.setRenderTarget(b))}let Be=x[we];Be===void 0&&(Be=new Tt,Be.layers.enable(we),Be.viewport=new rt,x[we]=Be),Be.matrix.fromArray(Ie.transform.matrix),Be.matrix.decompose(Be.position,Be.quaternion,Be.scale),Be.projectionMatrix.fromArray(Ie.projectionMatrix),Be.projectionMatrixInverse.copy(Be.projectionMatrix).invert(),Be.viewport.set(tt.x,tt.y,tt.width,tt.height),we===0&&(v.matrix.copy(Be.matrix),v.matrix.decompose(v.position,v.quaternion,v.scale)),se===!0&&v.cameras.push(Be)}const be=r.enabledFeatures;if(be&&be.includes("depth-sensing")){const we=f.getDepthInformation(_e[0]);we&&we.isValid&&we.texture&&M.init(e,we,r.renderState)}}for(let _e=0;_e<y.length;_e++){const se=E[_e],be=y[_e];se!==null&&be!==void 0&&be.update(se,te,u||o)}Me&&Me(q,te),te.detectedPlanes&&n.dispatchEvent({type:"planesdetected",data:te}),g=null}const $e=new ka;$e.setAnimationLoop(Ue),this.setAnimationLoop=function(q){Me=q},this.dispose=function(){}}}const C0=new l0,cf=new st;function uf(i,e){function t(p,c){p.matrixAutoUpdate===!0&&p.updateMatrix(),c.value.copy(p.matrix)}function n(p,c){c.color.getRGB(p.fogColor.value,za(i)),c.isFog?(p.fogNear.value=c.near,p.fogFar.value=c.far):c.isFogExp2&&(p.fogDensity.value=c.density)}function r(p,c,b,y,E){c.isMeshBasicMaterial||c.isMeshLambertMaterial?s(p,c):c.isMeshToonMaterial?(s(p,c),f(p,c)):c.isMeshPhongMaterial?(s(p,c),h(p,c)):c.isMeshStandardMaterial?(s(p,c),d(p,c),c.isMeshPhysicalMaterial&&m(p,c,E)):c.isMeshMatcapMaterial?(s(p,c),g(p,c)):c.isMeshDepthMaterial?s(p,c):c.isMeshDistanceMaterial?(s(p,c),M(p,c)):c.isMeshNormalMaterial?s(p,c):c.isLineBasicMaterial?(o(p,c),c.isLineDashedMaterial&&a(p,c)):c.isPointsMaterial?l(p,c,b,y):c.isSpriteMaterial?u(p,c):c.isShadowMaterial?(p.color.value.copy(c.color),p.opacity.value=c.opacity):c.isShaderMaterial&&(c.uniformsNeedUpdate=!1)}function s(p,c){p.opacity.value=c.opacity,c.color&&p.diffuse.value.copy(c.color),c.emissive&&p.emissive.value.copy(c.emissive).multiplyScalar(c.emissiveIntensity),c.map&&(p.map.value=c.map,t(c.map,p.mapTransform)),c.alphaMap&&(p.alphaMap.value=c.alphaMap,t(c.alphaMap,p.alphaMapTransform)),c.bumpMap&&(p.bumpMap.value=c.bumpMap,t(c.bumpMap,p.bumpMapTransform),p.bumpScale.value=c.bumpScale,c.side===xt&&(p.bumpScale.value*=-1)),c.normalMap&&(p.normalMap.value=c.normalMap,t(c.normalMap,p.normalMapTransform),p.normalScale.value.copy(c.normalScale),c.side===xt&&p.normalScale.value.negate()),c.displacementMap&&(p.displacementMap.value=c.displacementMap,t(c.displacementMap,p.displacementMapTransform),p.displacementScale.value=c.displacementScale,p.displacementBias.value=c.displacementBias),c.emissiveMap&&(p.emissiveMap.value=c.emissiveMap,t(c.emissiveMap,p.emissiveMapTransform)),c.specularMap&&(p.specularMap.value=c.specularMap,t(c.specularMap,p.specularMapTransform)),c.alphaTest>0&&(p.alphaTest.value=c.alphaTest);const b=e.get(c),y=b.envMap,E=b.envMapRotation;y&&(p.envMap.value=y,C0.copy(E),C0.x*=-1,C0.y*=-1,C0.z*=-1,y.isCubeTexture&&y.isRenderTargetTexture===!1&&(C0.y*=-1,C0.z*=-1),p.envMapRotation.value.setFromMatrix4(cf.makeRotationFromEuler(C0)),p.flipEnvMap.value=y.isCubeTexture&&y.isRenderTargetTexture===!1?-1:1,p.reflectivity.value=c.reflectivity,p.ior.value=c.ior,p.refractionRatio.value=c.refractionRatio),c.lightMap&&(p.lightMap.value=c.lightMap,p.lightMapIntensity.value=c.lightMapIntensity,t(c.lightMap,p.lightMapTransform)),c.aoMap&&(p.aoMap.value=c.aoMap,p.aoMapIntensity.value=c.aoMapIntensity,t(c.aoMap,p.aoMapTransform))}function o(p,c){p.diffuse.value.copy(c.color),p.opacity.value=c.opacity,c.map&&(p.map.value=c.map,t(c.map,p.mapTransform))}function a(p,c){p.dashSize.value=c.dashSize,p.totalSize.value=c.dashSize+c.gapSize,p.scale.value=c.scale}function l(p,c,b,y){p.diffuse.value.copy(c.color),p.opacity.value=c.opacity,p.size.value=c.size*b,p.scale.value=y*.5,c.map&&(p.map.value=c.map,t(c.map,p.uvTransform)),c.alphaMap&&(p.alphaMap.value=c.alphaMap,t(c.alphaMap,p.alphaMapTransform)),c.alphaTest>0&&(p.alphaTest.value=c.alphaTest)}function u(p,c){p.diffuse.value.copy(c.color),p.opacity.value=c.opacity,p.rotation.value=c.rotation,c.map&&(p.map.value=c.map,t(c.map,p.mapTransform)),c.alphaMap&&(p.alphaMap.value=c.alphaMap,t(c.alphaMap,p.alphaMapTransform)),c.alphaTest>0&&(p.alphaTest.value=c.alphaTest)}function h(p,c){p.specular.value.copy(c.specular),p.shininess.value=Math.max(c.shininess,1e-4)}function f(p,c){c.gradientMap&&(p.gradientMap.value=c.gradientMap)}function d(p,c){p.metalness.value=c.metalness,c.metalnessMap&&(p.metalnessMap.value=c.metalnessMap,t(c.metalnessMap,p.metalnessMapTransform)),p.roughness.value=c.roughness,c.roughnessMap&&(p.roughnessMap.value=c.roughnessMap,t(c.roughnessMap,p.roughnessMapTransform)),c.envMap&&(p.envMapIntensity.value=c.envMapIntensity)}function m(p,c,b){p.ior.value=c.ior,c.sheen>0&&(p.sheenColor.value.copy(c.sheenColor).multiplyScalar(c.sheen),p.sheenRoughness.value=c.sheenRoughness,c.sheenColorMap&&(p.sheenColorMap.value=c.sheenColorMap,t(c.sheenColorMap,p.sheenColorMapTransform)),c.sheenRoughnessMap&&(p.sheenRoughnessMap.value=c.sheenRoughnessMap,t(c.sheenRoughnessMap,p.sheenRoughnessMapTransform))),c.clearcoat>0&&(p.clearcoat.value=c.clearcoat,p.clearcoatRoughness.value=c.clearcoatRoughness,c.clearcoatMap&&(p.clearcoatMap.value=c.clearcoatMap,t(c.clearcoatMap,p.clearcoatMapTransform)),c.clearcoatRoughnessMap&&(p.clearcoatRoughnessMap.value=c.clearcoatRoughnessMap,t(c.clearcoatRoughnessMap,p.clearcoatRoughnessMapTransform)),c.clearcoatNormalMap&&(p.clearcoatNormalMap.value=c.clearcoatNormalMap,t(c.clearcoatNormalMap,p.clearcoatNormalMapTransform),p.clearcoatNormalScale.value.copy(c.clearcoatNormalScale),c.side===xt&&p.clearcoatNormalScale.value.negate())),c.dispersion>0&&(p.dispersion.value=c.dispersion),c.iridescence>0&&(p.iridescence.value=c.iridescence,p.iridescenceIOR.value=c.iridescenceIOR,p.iridescenceThicknessMinimum.value=c.iridescenceThicknessRange[0],p.iridescenceThicknessMaximum.value=c.iridescenceThicknessRange[1],c.iridescenceMap&&(p.iridescenceMap.value=c.iridescenceMap,t(c.iridescenceMap,p.iridescenceMapTransform)),c.iridescenceThicknessMap&&(p.iridescenceThicknessMap.value=c.iridescenceThicknessMap,t(c.iridescenceThicknessMap,p.iridescenceThicknessMapTransform))),c.transmission>0&&(p.transmission.value=c.transmission,p.transmissionSamplerMap.value=b.texture,p.transmissionSamplerSize.value.set(b.width,b.height),c.transmissionMap&&(p.transmissionMap.value=c.transmissionMap,t(c.transmissionMap,p.transmissionMapTransform)),p.thickness.value=c.thickness,c.thicknessMap&&(p.thicknessMap.value=c.thicknessMap,t(c.thicknessMap,p.thicknessMapTransform)),p.attenuationDistance.value=c.attenuationDistance,p.attenuationColor.value.copy(c.attenuationColor)),c.anisotropy>0&&(p.anisotropyVector.value.set(c.anisotropy*Math.cos(c.anisotropyRotation),c.anisotropy*Math.sin(c.anisotropyRotation)),c.anisotropyMap&&(p.anisotropyMap.value=c.anisotropyMap,t(c.anisotropyMap,p.anisotropyMapTransform))),p.specularIntensity.value=c.specularIntensity,p.specularColor.value.copy(c.specularColor),c.specularColorMap&&(p.specularColorMap.value=c.specularColorMap,t(c.specularColorMap,p.specularColorMapTransform)),c.specularIntensityMap&&(p.specularIntensityMap.value=c.specularIntensityMap,t(c.specularIntensityMap,p.specularIntensityMapTransform))}function g(p,c){c.matcap&&(p.matcap.value=c.matcap)}function M(p,c){const b=e.get(c).light;p.referencePosition.value.setFromMatrixPosition(b.matrixWorld),p.nearDistance.value=b.shadow.camera.near,p.farDistance.value=b.shadow.camera.far}return{refreshFogUniforms:n,refreshMaterialUniforms:r}}function hf(i,e,t,n){let r={},s={},o=[];const a=i.getParameter(i.MAX_UNIFORM_BUFFER_BINDINGS);function l(b,y){const E=y.program;n.uniformBlockBinding(b,E)}function u(b,y){let E=r[b.id];E===void 0&&(g(b),E=h(b),r[b.id]=E,b.addEventListener("dispose",p));const I=y.program;n.updateUBOMapping(b,I);const R=e.render.frame;s[b.id]!==R&&(d(b),s[b.id]=R)}function h(b){const y=f();b.__bindingPointIndex=y;const E=i.createBuffer(),I=b.__size,R=b.usage;return i.bindBuffer(i.UNIFORM_BUFFER,E),i.bufferData(i.UNIFORM_BUFFER,I,R),i.bindBuffer(i.UNIFORM_BUFFER,null),i.bindBufferBase(i.UNIFORM_BUFFER,y,E),E}function f(){for(let b=0;b<a;b++)if(o.indexOf(b)===-1)return o.push(b),b;return console.error("THREE.WebGLRenderer: Maximum number of simultaneously usable uniforms groups reached."),0}function d(b){const y=r[b.id],E=b.uniforms,I=b.__cache;i.bindBuffer(i.UNIFORM_BUFFER,y);for(let R=0,A=E.length;R<A;R++){const C=Array.isArray(E[R])?E[R]:[E[R]];for(let x=0,v=C.length;x<v;x++){const w=C[x];if(m(w,R,x,I)===!0){const H=w.__offset,B=Array.isArray(w.value)?w.value:[w.value];let X=0;for(let K=0;K<B.length;K++){const k=B[K],j=M(k);typeof k=="number"||typeof k=="boolean"?(w.__data[0]=k,i.bufferSubData(i.UNIFORM_BUFFER,H+X,w.__data)):k.isMatrix3?(w.__data[0]=k.elements[0],w.__data[1]=k.elements[1],w.__data[2]=k.elements[2],w.__data[3]=0,w.__data[4]=k.elements[3],w.__data[5]=k.elements[4],w.__data[6]=k.elements[5],w.__data[7]=0,w.__data[8]=k.elements[6],w.__data[9]=k.elements[7],w.__data[10]=k.elements[8],w.__data[11]=0):(k.toArray(w.__data,X),X+=j.storage/Float32Array.BYTES_PER_ELEMENT)}i.bufferSubData(i.UNIFORM_BUFFER,H,w.__data)}}}i.bindBuffer(i.UNIFORM_BUFFER,null)}function m(b,y,E,I){const R=b.value,A=y+"_"+E;if(I[A]===void 0)return typeof R=="number"||typeof R=="boolean"?I[A]=R:I[A]=R.clone(),!0;{const C=I[A];if(typeof R=="number"||typeof R=="boolean"){if(C!==R)return I[A]=R,!0}else if(C.equals(R)===!1)return C.copy(R),!0}return!1}function g(b){const y=b.uniforms;let E=0;const I=16;for(let A=0,C=y.length;A<C;A++){const x=Array.isArray(y[A])?y[A]:[y[A]];for(let v=0,w=x.length;v<w;v++){const H=x[v],B=Array.isArray(H.value)?H.value:[H.value];for(let X=0,K=B.length;X<K;X++){const k=B[X],j=M(k),V=E%I,re=V%j.boundary,ue=V+re;E+=re,ue!==0&&I-ue<j.storage&&(E+=I-ue),H.__data=new Float32Array(j.storage/Float32Array.BYTES_PER_ELEMENT),H.__offset=E,E+=j.storage}}}const R=E%I;return R>0&&(E+=I-R),b.__size=E,b.__cache={},this}function M(b){const y={boundary:0,storage:0};return typeof b=="number"||typeof b=="boolean"?(y.boundary=4,y.storage=4):b.isVector2?(y.boundary=8,y.storage=8):b.isVector3||b.isColor?(y.boundary=16,y.storage=12):b.isVector4?(y.boundary=16,y.storage=16):b.isMatrix3?(y.boundary=48,y.storage=48):b.isMatrix4?(y.boundary=64,y.storage=64):b.isTexture?console.warn("THREE.WebGLRenderer: Texture samplers can not be part of an uniforms group."):console.warn("THREE.WebGLRenderer: Unsupported uniform value type.",b),y}function p(b){const y=b.target;y.removeEventListener("dispose",p);const E=o.indexOf(y.__bindingPointIndex);o.splice(E,1),i.deleteBuffer(r[y.id]),delete r[y.id],delete s[y.id]}function c(){for(const b in r)i.deleteBuffer(r[b]);o=[],r={},s={}}return{bind:l,update:u,dispose:c}}class df{constructor(e={}){const{canvas:t=Jo(),context:n=null,depth:r=!0,stencil:s=!1,alpha:o=!1,antialias:a=!1,premultipliedAlpha:l=!0,preserveDrawingBuffer:u=!1,powerPreference:h="default",failIfMajorPerformanceCaveat:f=!1,reverseDepthBuffer:d=!1}=e;this.isWebGLRenderer=!0;let m;if(n!==null){if(typeof WebGLRenderingContext<"u"&&n instanceof WebGLRenderingContext)throw new Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");m=n.getContextAttributes().alpha}else m=o;const g=new Uint32Array(4),M=new Int32Array(4);let p=null,c=null;const b=[],y=[];this.domElement=t,this.debug={checkShaderErrors:!0,onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this._outputColorSpace=Ct,this.toneMapping=S0,this.toneMappingExposure=1;const E=this;let I=!1,R=0,A=0,C=null,x=-1,v=null;const w=new rt,H=new rt;let B=null;const X=new ke(0);let K=0,k=t.width,j=t.height,V=1,re=null,ue=null;const Me=new rt(0,0,k,j),Ue=new rt(0,0,k,j);let $e=!1;const q=new Va;let te=!1,_e=!1;const se=new st,be=new st,we=new F,Ie=new rt,tt={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0};let Be=!1;function it(){return C===null?V:1}let U=n;function At(S,L){return t.getContext(S,L)}try{const S={alpha:!0,depth:r,stencil:s,antialias:a,premultipliedAlpha:l,preserveDrawingBuffer:u,powerPreference:h,failIfMajorPerformanceCaveat:f};if("setAttribute"in t&&t.setAttribute("data-engine",`three.js r${Kr}`),t.addEventListener("webglcontextlost",$,!1),t.addEventListener("webglcontextrestored",ce,!1),t.addEventListener("webglcontextcreationerror",oe,!1),U===null){const L="webgl2";if(U=At(L,S),U===null)throw At(L)?new Error("Error creating WebGL context with your selected attributes."):new Error("Error creating WebGL context.")}}catch(S){throw console.error("THREE.WebGLRenderer: "+S.message),S}let Ne,Fe,Ee,Je,Se,T,_,N,Y,Z,W,ve,ae,he,ze,J,de,ye,Te,fe,Oe,Le,Ze,P;function ie(){Ne=new gh(U),Ne.init(),Le=new tf(U,Ne),Fe=new ch(U,Ne,e,Le),Ee=new Jd(U,Ne),Fe.reverseDepthBuffer&&d&&Ee.buffers.depth.setReversed(!0),Je=new xh(U),Se=new Od,T=new ef(U,Ne,Ee,Se,Fe,Le,Je),_=new hh(E),N=new mh(E),Y=new Tl(U),Ze=new oh(U,Y),Z=new _h(U,Y,Je,Ze),W=new Sh(U,Z,Y,Je),Te=new Mh(U,Fe,T),J=new uh(Se),ve=new Fd(E,_,N,Ne,Fe,Ze,J),ae=new uf(E,Se),he=new zd,ze=new Xd(Ne),ye=new ah(E,_,N,Ee,W,m,l),de=new Zd(E,W,Fe),P=new hf(U,Je,Fe,Ee),fe=new lh(U,Ne,Je),Oe=new vh(U,Ne,Je),Je.programs=ve.programs,E.capabilities=Fe,E.extensions=Ne,E.properties=Se,E.renderLists=he,E.shadowMap=de,E.state=Ee,E.info=Je}ie();const G=new lf(E,U);this.xr=G,this.getContext=function(){return U},this.getContextAttributes=function(){return U.getContextAttributes()},this.forceContextLoss=function(){const S=Ne.get("WEBGL_lose_context");S&&S.loseContext()},this.forceContextRestore=function(){const S=Ne.get("WEBGL_lose_context");S&&S.restoreContext()},this.getPixelRatio=function(){return V},this.setPixelRatio=function(S){S!==void 0&&(V=S,this.setSize(k,j,!1))},this.getSize=function(S){return S.set(k,j)},this.setSize=function(S,L,O=!0){if(G.isPresenting){console.warn("THREE.WebGLRenderer: Can't change size while VR device is presenting.");return}k=S,j=L,t.width=Math.floor(S*V),t.height=Math.floor(L*V),O===!0&&(t.style.width=S+"px",t.style.height=L+"px"),this.setViewport(0,0,S,L)},this.getDrawingBufferSize=function(S){return S.set(k*V,j*V).floor()},this.setDrawingBufferSize=function(S,L,O){k=S,j=L,V=O,t.width=Math.floor(S*O),t.height=Math.floor(L*O),this.setViewport(0,0,S,L)},this.getCurrentViewport=function(S){return S.copy(w)},this.getViewport=function(S){return S.copy(Me)},this.setViewport=function(S,L,O,z){S.isVector4?Me.set(S.x,S.y,S.z,S.w):Me.set(S,L,O,z),Ee.viewport(w.copy(Me).multiplyScalar(V).round())},this.getScissor=function(S){return S.copy(Ue)},this.setScissor=function(S,L,O,z){S.isVector4?Ue.set(S.x,S.y,S.z,S.w):Ue.set(S,L,O,z),Ee.scissor(H.copy(Ue).multiplyScalar(V).round())},this.getScissorTest=function(){return $e},this.setScissorTest=function(S){Ee.setScissorTest($e=S)},this.setOpaqueSort=function(S){re=S},this.setTransparentSort=function(S){ue=S},this.getClearColor=function(S){return S.copy(ye.getClearColor())},this.setClearColor=function(){ye.setClearColor.apply(ye,arguments)},this.getClearAlpha=function(){return ye.getClearAlpha()},this.setClearAlpha=function(){ye.setClearAlpha.apply(ye,arguments)},this.clear=function(S=!0,L=!0,O=!0){let z=0;if(S){let D=!1;if(C!==null){const ee=C.texture.format;D=ee===ts||ee===es||ee===Qr}if(D){const ee=C.texture.type,le=ee===o0||ee===z0||ee===Pn||ee===dn||ee===jr||ee===Jr,pe=ye.getClearColor(),me=ye.getClearAlpha(),Ae=pe.r,Ce=pe.g,ge=pe.b;le?(g[0]=Ae,g[1]=Ce,g[2]=ge,g[3]=me,U.clearBufferuiv(U.COLOR,0,g)):(M[0]=Ae,M[1]=Ce,M[2]=ge,M[3]=me,U.clearBufferiv(U.COLOR,0,M))}else z|=U.COLOR_BUFFER_BIT}L&&(z|=U.DEPTH_BUFFER_BIT),O&&(z|=U.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(4294967295)),U.clear(z)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.dispose=function(){t.removeEventListener("webglcontextlost",$,!1),t.removeEventListener("webglcontextrestored",ce,!1),t.removeEventListener("webglcontextcreationerror",oe,!1),he.dispose(),ze.dispose(),Se.dispose(),_.dispose(),N.dispose(),W.dispose(),Ze.dispose(),P.dispose(),ve.dispose(),G.dispose(),G.removeEventListener("sessionstart",ss),G.removeEventListener("sessionend",as),y0.stop()};function $(S){S.preventDefault(),console.log("THREE.WebGLRenderer: Context Lost."),I=!0}function ce(){console.log("THREE.WebGLRenderer: Context Restored."),I=!1;const S=Je.autoReset,L=de.enabled,O=de.autoUpdate,z=de.needsUpdate,D=de.type;ie(),Je.autoReset=S,de.enabled=L,de.autoUpdate=O,de.needsUpdate=z,de.type=D}function oe(S){console.error("THREE.WebGLRenderer: A WebGL context could not be created. Reason: ",S.statusMessage)}function Re(S){const L=S.target;L.removeEventListener("dispose",Re),nt(L)}function nt(S){ut(S),Se.remove(S)}function ut(S){const L=Se.get(S).programs;L!==void 0&&(L.forEach(function(O){ve.releaseProgram(O)}),S.isShaderMaterial&&ve.releaseShaderCache(S))}this.renderBufferDirect=function(S,L,O,z,D,ee){L===null&&(L=tt);const le=D.isMesh&&D.matrixWorld.determinant()<0,pe=so(S,L,O,z,D);Ee.setMaterial(z,le);let me=O.index,Ae=1;if(z.wireframe===!0){if(me=Z.getWireframeAttribute(O),me===void 0)return;Ae=2}const Ce=O.drawRange,ge=O.attributes.position;let Ge=Ce.start*Ae,je=(Ce.start+Ce.count)*Ae;ee!==null&&(Ge=Math.max(Ge,ee.start*Ae),je=Math.min(je,(ee.start+ee.count)*Ae)),me!==null?(Ge=Math.max(Ge,0),je=Math.min(je,me.count)):ge!=null&&(Ge=Math.max(Ge,0),je=Math.min(je,ge.count));const Qe=je-Ge;if(Qe<0||Qe===1/0)return;Ze.setup(D,z,pe,O,me);let gt,We=fe;if(me!==null&&(gt=Y.get(me),We=Oe,We.setIndex(gt)),D.isMesh)z.wireframe===!0?(Ee.setLineWidth(z.wireframeLinewidth*it()),We.setMode(U.LINES)):We.setMode(U.TRIANGLES);else if(D.isLine){let xe=z.linewidth;xe===void 0&&(xe=1),Ee.setLineWidth(xe*it()),D.isLineSegments?We.setMode(U.LINES):D.isLineLoop?We.setMode(U.LINE_LOOP):We.setMode(U.LINE_STRIP)}else D.isPoints?We.setMode(U.POINTS):D.isSprite&&We.setMode(U.TRIANGLES);if(D.isBatchedMesh)if(D._multiDrawInstances!==null)We.renderMultiDrawInstances(D._multiDrawStarts,D._multiDrawCounts,D._multiDrawCount,D._multiDrawInstances);else if(Ne.get("WEBGL_multi_draw"))We.renderMultiDraw(D._multiDrawStarts,D._multiDrawCounts,D._multiDrawCount);else{const xe=D._multiDrawStarts,qt=D._multiDrawCounts,Xe=D._multiDrawCount,Lt=me?Y.get(me).bytesPerElement:1,G0=Se.get(z).currentProgram.getUniforms();for(let Et=0;Et<Xe;Et++)G0.setValue(U,"_gl_DrawID",Et),We.render(xe[Et]/Lt,qt[Et])}else if(D.isInstancedMesh)We.renderInstances(Ge,Qe,D.count);else if(O.isInstancedBufferGeometry){const xe=O._maxInstanceCount!==void 0?O._maxInstanceCount:1/0,qt=Math.min(O.instanceCount,xe);We.renderInstances(Ge,Qe,qt)}else We.render(Ge,Qe)};function qe(S,L,O){S.transparent===!0&&S.side===t0&&S.forceSinglePass===!1?(S.side=xt,S.needsUpdate=!0,Bn(S,L,O),S.side=E0,S.needsUpdate=!0,Bn(S,L,O),S.side=t0):Bn(S,L,O)}this.compile=function(S,L,O=null){O===null&&(O=S),c=ze.get(O),c.init(L),y.push(c),O.traverseVisible(function(D){D.isLight&&D.layers.test(L.layers)&&(c.pushLight(D),D.castShadow&&c.pushShadow(D))}),S!==O&&S.traverseVisible(function(D){D.isLight&&D.layers.test(L.layers)&&(c.pushLight(D),D.castShadow&&c.pushShadow(D))}),c.setupLights();const z=new Set;return S.traverse(function(D){if(!(D.isMesh||D.isPoints||D.isLine||D.isSprite))return;const ee=D.material;if(ee)if(Array.isArray(ee))for(let le=0;le<ee.length;le++){const pe=ee[le];qe(pe,O,D),z.add(pe)}else qe(ee,O,D),z.add(ee)}),y.pop(),c=null,z},this.compileAsync=function(S,L,O=null){const z=this.compile(S,L,O);return new Promise(D=>{function ee(){if(z.forEach(function(le){Se.get(le).currentProgram.isReady()&&z.delete(le)}),z.size===0){D(S);return}setTimeout(ee,10)}Ne.get("KHR_parallel_shader_compile")!==null?ee():setTimeout(ee,10)})};let Pt=null;function Xt(S){Pt&&Pt(S)}function ss(){y0.stop()}function as(){y0.start()}const y0=new ka;y0.setAnimationLoop(Xt),typeof self<"u"&&y0.setContext(self),this.setAnimationLoop=function(S){Pt=S,G.setAnimationLoop(S),S===null?y0.stop():y0.start()},G.addEventListener("sessionstart",ss),G.addEventListener("sessionend",as),this.render=function(S,L){if(L!==void 0&&L.isCamera!==!0){console.error("THREE.WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(I===!0)return;if(S.matrixWorldAutoUpdate===!0&&S.updateMatrixWorld(),L.parent===null&&L.matrixWorldAutoUpdate===!0&&L.updateMatrixWorld(),G.enabled===!0&&G.isPresenting===!0&&(G.cameraAutoUpdate===!0&&G.updateCamera(L),L=G.getCamera()),S.isScene===!0&&S.onBeforeRender(E,S,L,C),c=ze.get(S,y.length),c.init(L),y.push(c),be.multiplyMatrices(L.projectionMatrix,L.matrixWorldInverse),q.setFromProjectionMatrix(be),_e=this.localClippingEnabled,te=J.init(this.clippingPlanes,_e),p=he.get(S,b.length),p.init(),b.push(p),G.enabled===!0&&G.isPresenting===!0){const ee=E.xr.getDepthSensingMesh();ee!==null&&wi(ee,L,-1/0,E.sortObjects)}wi(S,L,0,E.sortObjects),p.finish(),E.sortObjects===!0&&p.sort(re,ue),Be=G.enabled===!1||G.isPresenting===!1||G.hasDepthSensing()===!1,Be&&ye.addToRenderList(p,S),this.info.render.frame++,te===!0&&J.beginShadows();const O=c.state.shadowsArray;de.render(O,S,L),te===!0&&J.endShadows(),this.info.autoReset===!0&&this.info.reset();const z=p.opaque,D=p.transmissive;if(c.setupLights(),L.isArrayCamera){const ee=L.cameras;if(D.length>0)for(let le=0,pe=ee.length;le<pe;le++){const me=ee[le];ls(z,D,S,me)}Be&&ye.render(S);for(let le=0,pe=ee.length;le<pe;le++){const me=ee[le];os(p,S,me,me.viewport)}}else D.length>0&&ls(z,D,S,L),Be&&ye.render(S),os(p,S,L);C!==null&&(T.updateMultisampleRenderTarget(C),T.updateRenderTargetMipmap(C)),S.isScene===!0&&S.onAfterRender(E,S,L),Ze.resetDefaultState(),x=-1,v=null,y.pop(),y.length>0?(c=y[y.length-1],te===!0&&J.setGlobalState(E.clippingPlanes,c.state.camera)):c=null,b.pop(),b.length>0?p=b[b.length-1]:p=null};function wi(S,L,O,z){if(S.visible===!1)return;if(S.layers.test(L.layers)){if(S.isGroup)O=S.renderOrder;else if(S.isLOD)S.autoUpdate===!0&&S.update(L);else if(S.isLight)c.pushLight(S),S.castShadow&&c.pushShadow(S);else if(S.isSprite){if(!S.frustumCulled||q.intersectsSprite(S)){z&&Ie.setFromMatrixPosition(S.matrixWorld).applyMatrix4(be);const le=W.update(S),pe=S.material;pe.visible&&p.push(S,le,pe,O,Ie.z,null)}}else if((S.isMesh||S.isLine||S.isPoints)&&(!S.frustumCulled||q.intersectsObject(S))){const le=W.update(S),pe=S.material;if(z&&(S.boundingSphere!==void 0?(S.boundingSphere===null&&S.computeBoundingSphere(),Ie.copy(S.boundingSphere.center)):(le.boundingSphere===null&&le.computeBoundingSphere(),Ie.copy(le.boundingSphere.center)),Ie.applyMatrix4(S.matrixWorld).applyMatrix4(be)),Array.isArray(pe)){const me=le.groups;for(let Ae=0,Ce=me.length;Ae<Ce;Ae++){const ge=me[Ae],Ge=pe[ge.materialIndex];Ge&&Ge.visible&&p.push(S,le,Ge,O,Ie.z,ge)}}else pe.visible&&p.push(S,le,pe,O,Ie.z,null)}}const ee=S.children;for(let le=0,pe=ee.length;le<pe;le++)wi(ee[le],L,O,z)}function os(S,L,O,z){const D=S.opaque,ee=S.transmissive,le=S.transparent;c.setupLightsView(O),te===!0&&J.setGlobalState(E.clippingPlanes,O),z&&Ee.viewport(w.copy(z)),D.length>0&&On(D,L,O),ee.length>0&&On(ee,L,O),le.length>0&&On(le,L,O),Ee.buffers.depth.setTest(!0),Ee.buffers.depth.setMask(!0),Ee.buffers.color.setMask(!0),Ee.setPolygonOffset(!1)}function ls(S,L,O,z){if((O.isScene===!0?O.overrideMaterial:null)!==null)return;c.state.transmissionRenderTarget[z.id]===void 0&&(c.state.transmissionRenderTarget[z.id]=new H0(1,1,{generateMipmaps:!0,type:Ne.has("EXT_color_buffer_half_float")||Ne.has("EXT_color_buffer_float")?Ln:o0,minFilter:O0,samples:4,stencilBuffer:s,resolveDepthBuffer:!1,resolveStencilBuffer:!1,colorSpace:He.workingColorSpace}));const ee=c.state.transmissionRenderTarget[z.id],le=z.viewport||w;ee.setSize(le.z,le.w);const pe=E.getRenderTarget();E.setRenderTarget(ee),E.getClearColor(X),K=E.getClearAlpha(),K<1&&E.setClearColor(16777215,.5),E.clear(),Be&&ye.render(O);const me=E.toneMapping;E.toneMapping=S0;const Ae=z.viewport;if(z.viewport!==void 0&&(z.viewport=void 0),c.setupLightsView(z),te===!0&&J.setGlobalState(E.clippingPlanes,z),On(S,O,z),T.updateMultisampleRenderTarget(ee),T.updateRenderTargetMipmap(ee),Ne.has("WEBGL_multisampled_render_to_texture")===!1){let Ce=!1;for(let ge=0,Ge=L.length;ge<Ge;ge++){const je=L[ge],Qe=je.object,gt=je.geometry,We=je.material,xe=je.group;if(We.side===t0&&Qe.layers.test(z.layers)){const qt=We.side;We.side=xt,We.needsUpdate=!0,cs(Qe,O,z,gt,We,xe),We.side=qt,We.needsUpdate=!0,Ce=!0}}Ce===!0&&(T.updateMultisampleRenderTarget(ee),T.updateRenderTargetMipmap(ee))}E.setRenderTarget(pe),E.setClearColor(X,K),Ae!==void 0&&(z.viewport=Ae),E.toneMapping=me}function On(S,L,O){const z=L.isScene===!0?L.overrideMaterial:null;for(let D=0,ee=S.length;D<ee;D++){const le=S[D],pe=le.object,me=le.geometry,Ae=z===null?le.material:z,Ce=le.group;pe.layers.test(O.layers)&&cs(pe,L,O,me,Ae,Ce)}}function cs(S,L,O,z,D,ee){S.onBeforeRender(E,L,O,z,D,ee),S.modelViewMatrix.multiplyMatrices(O.matrixWorldInverse,S.matrixWorld),S.normalMatrix.getNormalMatrix(S.modelViewMatrix),D.onBeforeRender(E,L,O,z,S,ee),D.transparent===!0&&D.side===t0&&D.forceSinglePass===!1?(D.side=xt,D.needsUpdate=!0,E.renderBufferDirect(O,L,z,D,S,ee),D.side=E0,D.needsUpdate=!0,E.renderBufferDirect(O,L,z,D,S,ee),D.side=t0):E.renderBufferDirect(O,L,z,D,S,ee),S.onAfterRender(E,L,O,z,D,ee)}function Bn(S,L,O){L.isScene!==!0&&(L=tt);const z=Se.get(S),D=c.state.lights,ee=c.state.shadowsArray,le=D.state.version,pe=ve.getParameters(S,D.state,ee,L,O),me=ve.getProgramCacheKey(pe);let Ae=z.programs;z.environment=S.isMeshStandardMaterial?L.environment:null,z.fog=L.fog,z.envMap=(S.isMeshStandardMaterial?N:_).get(S.envMap||z.environment),z.envMapRotation=z.environment!==null&&S.envMap===null?L.environmentRotation:S.envMapRotation,Ae===void 0&&(S.addEventListener("dispose",Re),Ae=new Map,z.programs=Ae);let Ce=Ae.get(me);if(Ce!==void 0){if(z.currentProgram===Ce&&z.lightsStateVersion===le)return hs(S,pe),Ce}else pe.uniforms=ve.getUniforms(S),S.onBeforeCompile(pe,E),Ce=ve.acquireProgram(pe,me),Ae.set(me,Ce),z.uniforms=pe.uniforms;const ge=z.uniforms;return(!S.isShaderMaterial&&!S.isRawShaderMaterial||S.clipping===!0)&&(ge.clippingPlanes=J.uniform),hs(S,pe),z.needsLights=oo(S),z.lightsStateVersion=le,z.needsLights&&(ge.ambientLightColor.value=D.state.ambient,ge.lightProbe.value=D.state.probe,ge.directionalLights.value=D.state.directional,ge.directionalLightShadows.value=D.state.directionalShadow,ge.spotLights.value=D.state.spot,ge.spotLightShadows.value=D.state.spotShadow,ge.rectAreaLights.value=D.state.rectArea,ge.ltc_1.value=D.state.rectAreaLTC1,ge.ltc_2.value=D.state.rectAreaLTC2,ge.pointLights.value=D.state.point,ge.pointLightShadows.value=D.state.pointShadow,ge.hemisphereLights.value=D.state.hemi,ge.directionalShadowMap.value=D.state.directionalShadowMap,ge.directionalShadowMatrix.value=D.state.directionalShadowMatrix,ge.spotShadowMap.value=D.state.spotShadowMap,ge.spotLightMatrix.value=D.state.spotLightMatrix,ge.spotLightMap.value=D.state.spotLightMap,ge.pointShadowMap.value=D.state.pointShadowMap,ge.pointShadowMatrix.value=D.state.pointShadowMatrix),z.currentProgram=Ce,z.uniformsList=null,Ce}function us(S){if(S.uniformsList===null){const L=S.currentProgram.getUniforms();S.uniformsList=fi.seqWithValue(L.seq,S.uniforms)}return S.uniformsList}function hs(S,L){const O=Se.get(S);O.outputColorSpace=L.outputColorSpace,O.batching=L.batching,O.batchingColor=L.batchingColor,O.instancing=L.instancing,O.instancingColor=L.instancingColor,O.instancingMorph=L.instancingMorph,O.skinning=L.skinning,O.morphTargets=L.morphTargets,O.morphNormals=L.morphNormals,O.morphColors=L.morphColors,O.morphTargetsCount=L.morphTargetsCount,O.numClippingPlanes=L.numClippingPlanes,O.numIntersection=L.numClipIntersection,O.vertexAlphas=L.vertexAlphas,O.vertexTangents=L.vertexTangents,O.toneMapping=L.toneMapping}function so(S,L,O,z,D){L.isScene!==!0&&(L=tt),T.resetTextureUnits();const ee=L.fog,le=z.isMeshStandardMaterial?L.environment:null,pe=C===null?E.outputColorSpace:C.isXRRenderTarget===!0?C.texture.colorSpace:mn,me=(z.isMeshStandardMaterial?N:_).get(z.envMap||le),Ae=z.vertexColors===!0&&!!O.attributes.color&&O.attributes.color.itemSize===4,Ce=!!O.attributes.tangent&&(!!z.normalMap||z.anisotropy>0),ge=!!O.morphAttributes.position,Ge=!!O.morphAttributes.normal,je=!!O.morphAttributes.color;let Qe=S0;z.toneMapped&&(C===null||C.isXRRenderTarget===!0)&&(Qe=E.toneMapping);const gt=O.morphAttributes.position||O.morphAttributes.normal||O.morphAttributes.color,We=gt!==void 0?gt.length:0,xe=Se.get(z),qt=c.state.lights;if(te===!0&&(_e===!0||S!==v)){const wt=S===v&&z.id===x;J.setState(z,S,wt)}let Xe=!1;z.version===xe.__version?(xe.needsLights&&xe.lightsStateVersion!==qt.state.version||xe.outputColorSpace!==pe||D.isBatchedMesh&&xe.batching===!1||!D.isBatchedMesh&&xe.batching===!0||D.isBatchedMesh&&xe.batchingColor===!0&&D.colorTexture===null||D.isBatchedMesh&&xe.batchingColor===!1&&D.colorTexture!==null||D.isInstancedMesh&&xe.instancing===!1||!D.isInstancedMesh&&xe.instancing===!0||D.isSkinnedMesh&&xe.skinning===!1||!D.isSkinnedMesh&&xe.skinning===!0||D.isInstancedMesh&&xe.instancingColor===!0&&D.instanceColor===null||D.isInstancedMesh&&xe.instancingColor===!1&&D.instanceColor!==null||D.isInstancedMesh&&xe.instancingMorph===!0&&D.morphTexture===null||D.isInstancedMesh&&xe.instancingMorph===!1&&D.morphTexture!==null||xe.envMap!==me||z.fog===!0&&xe.fog!==ee||xe.numClippingPlanes!==void 0&&(xe.numClippingPlanes!==J.numPlanes||xe.numIntersection!==J.numIntersection)||xe.vertexAlphas!==Ae||xe.vertexTangents!==Ce||xe.morphTargets!==ge||xe.morphNormals!==Ge||xe.morphColors!==je||xe.toneMapping!==Qe||xe.morphTargetsCount!==We)&&(Xe=!0):(Xe=!0,xe.__version=z.version);let Lt=xe.currentProgram;Xe===!0&&(Lt=Bn(z,L,D));let G0=!1,Et=!1,xn=!1;const et=Lt.getUniforms(),Ht=xe.uniforms;if(Ee.useProgram(Lt.program)&&(G0=!0,Et=!0,xn=!0),z.id!==x&&(x=z.id,Et=!0),G0||v!==S){Ee.buffers.depth.getReversed()?(se.copy(S.projectionMatrix),el(se),tl(se),et.setValue(U,"projectionMatrix",se)):et.setValue(U,"projectionMatrix",S.projectionMatrix),et.setValue(U,"viewMatrix",S.matrixWorldInverse);const c0=et.map.cameraPosition;c0!==void 0&&c0.setValue(U,we.setFromMatrixPosition(S.matrixWorld)),Fe.logarithmicDepthBuffer&&et.setValue(U,"logDepthBufFC",2/(Math.log(S.far+1)/Math.LN2)),(z.isMeshPhongMaterial||z.isMeshToonMaterial||z.isMeshLambertMaterial||z.isMeshBasicMaterial||z.isMeshStandardMaterial||z.isShaderMaterial)&&et.setValue(U,"isOrthographic",S.isOrthographicCamera===!0),v!==S&&(v=S,Et=!0,xn=!0)}if(D.isSkinnedMesh){et.setOptional(U,D,"bindMatrix"),et.setOptional(U,D,"bindMatrixInverse");const wt=D.skeleton;wt&&(wt.boneTexture===null&&wt.computeBoneTexture(),et.setValue(U,"boneTexture",wt.boneTexture,T))}D.isBatchedMesh&&(et.setOptional(U,D,"batchingTexture"),et.setValue(U,"batchingTexture",D._matricesTexture,T),et.setOptional(U,D,"batchingIdTexture"),et.setValue(U,"batchingIdTexture",D._indirectTexture,T),et.setOptional(U,D,"batchingColorTexture"),D._colorsTexture!==null&&et.setValue(U,"batchingColorTexture",D._colorsTexture,T));const Mn=O.morphAttributes;if((Mn.position!==void 0||Mn.normal!==void 0||Mn.color!==void 0)&&Te.update(D,O,Lt),(Et||xe.receiveShadow!==D.receiveShadow)&&(xe.receiveShadow=D.receiveShadow,et.setValue(U,"receiveShadow",D.receiveShadow)),z.isMeshGouraudMaterial&&z.envMap!==null&&(Ht.envMap.value=me,Ht.flipEnvMap.value=me.isCubeTexture&&me.isRenderTargetTexture===!1?-1:1),z.isMeshStandardMaterial&&z.envMap===null&&L.environment!==null&&(Ht.envMapIntensity.value=L.environmentIntensity),Et&&(et.setValue(U,"toneMappingExposure",E.toneMappingExposure),xe.needsLights&&ao(Ht,xn),ee&&z.fog===!0&&ae.refreshFogUniforms(Ht,ee),ae.refreshMaterialUniforms(Ht,z,V,j,c.state.transmissionRenderTarget[S.id]),fi.upload(U,us(xe),Ht,T)),z.isShaderMaterial&&z.uniformsNeedUpdate===!0&&(fi.upload(U,us(xe),Ht,T),z.uniformsNeedUpdate=!1),z.isSpriteMaterial&&et.setValue(U,"center",D.center),et.setValue(U,"modelViewMatrix",D.modelViewMatrix),et.setValue(U,"normalMatrix",D.normalMatrix),et.setValue(U,"modelMatrix",D.matrixWorld),z.isShaderMaterial||z.isRawShaderMaterial){const wt=z.uniformsGroups;for(let c0=0,u0=wt.length;c0<u0;c0++){const ds=wt[c0];P.update(ds,Lt),P.bind(ds,Lt)}}return Lt}function ao(S,L){S.ambientLightColor.needsUpdate=L,S.lightProbe.needsUpdate=L,S.directionalLights.needsUpdate=L,S.directionalLightShadows.needsUpdate=L,S.pointLights.needsUpdate=L,S.pointLightShadows.needsUpdate=L,S.spotLights.needsUpdate=L,S.spotLightShadows.needsUpdate=L,S.rectAreaLights.needsUpdate=L,S.hemisphereLights.needsUpdate=L}function oo(S){return S.isMeshLambertMaterial||S.isMeshToonMaterial||S.isMeshPhongMaterial||S.isMeshStandardMaterial||S.isShadowMaterial||S.isShaderMaterial&&S.lights===!0}this.getActiveCubeFace=function(){return R},this.getActiveMipmapLevel=function(){return A},this.getRenderTarget=function(){return C},this.setRenderTargetTextures=function(S,L,O){Se.get(S.texture).__webglTexture=L,Se.get(S.depthTexture).__webglTexture=O;const z=Se.get(S);z.__hasExternalTextures=!0,z.__autoAllocateDepthBuffer=O===void 0,z.__autoAllocateDepthBuffer||Ne.has("WEBGL_multisampled_render_to_texture")===!0&&(console.warn("THREE.WebGLRenderer: Render-to-texture extension was disabled because an external texture was provided"),z.__useRenderToTexture=!1)},this.setRenderTargetFramebuffer=function(S,L){const O=Se.get(S);O.__webglFramebuffer=L,O.__useDefaultFramebuffer=L===void 0},this.setRenderTarget=function(S,L=0,O=0){C=S,R=L,A=O;let z=!0,D=null,ee=!1,le=!1;if(S){const me=Se.get(S);if(me.__useDefaultFramebuffer!==void 0)Ee.bindFramebuffer(U.FRAMEBUFFER,null),z=!1;else if(me.__webglFramebuffer===void 0)T.setupRenderTarget(S);else if(me.__hasExternalTextures)T.rebindTextures(S,Se.get(S.texture).__webglTexture,Se.get(S.depthTexture).__webglTexture);else if(S.depthBuffer){const ge=S.depthTexture;if(me.__boundDepthTexture!==ge){if(ge!==null&&Se.has(ge)&&(S.width!==ge.image.width||S.height!==ge.image.height))throw new Error("WebGLRenderTarget: Attached DepthTexture is initialized to the incorrect size.");T.setupDepthRenderbuffer(S)}}const Ae=S.texture;(Ae.isData3DTexture||Ae.isDataArrayTexture||Ae.isCompressedArrayTexture)&&(le=!0);const Ce=Se.get(S).__webglFramebuffer;S.isWebGLCubeRenderTarget?(Array.isArray(Ce[L])?D=Ce[L][O]:D=Ce[L],ee=!0):S.samples>0&&T.useMultisampledRTT(S)===!1?D=Se.get(S).__webglMultisampledFramebuffer:Array.isArray(Ce)?D=Ce[O]:D=Ce,w.copy(S.viewport),H.copy(S.scissor),B=S.scissorTest}else w.copy(Me).multiplyScalar(V).floor(),H.copy(Ue).multiplyScalar(V).floor(),B=$e;if(Ee.bindFramebuffer(U.FRAMEBUFFER,D)&&z&&Ee.drawBuffers(S,D),Ee.viewport(w),Ee.scissor(H),Ee.setScissorTest(B),ee){const me=Se.get(S.texture);U.framebufferTexture2D(U.FRAMEBUFFER,U.COLOR_ATTACHMENT0,U.TEXTURE_CUBE_MAP_POSITIVE_X+L,me.__webglTexture,O)}else if(le){const me=Se.get(S.texture),Ae=L||0;U.framebufferTextureLayer(U.FRAMEBUFFER,U.COLOR_ATTACHMENT0,me.__webglTexture,O||0,Ae)}x=-1},this.readRenderTargetPixels=function(S,L,O,z,D,ee,le){if(!(S&&S.isWebGLRenderTarget)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let pe=Se.get(S).__webglFramebuffer;if(S.isWebGLCubeRenderTarget&&le!==void 0&&(pe=pe[le]),pe){Ee.bindFramebuffer(U.FRAMEBUFFER,pe);try{const me=S.texture,Ae=me.format,Ce=me.type;if(!Fe.textureFormatReadable(Ae)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(!Fe.textureTypeReadable(Ce)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}L>=0&&L<=S.width-z&&O>=0&&O<=S.height-D&&U.readPixels(L,O,z,D,Le.convert(Ae),Le.convert(Ce),ee)}finally{const me=C!==null?Se.get(C).__webglFramebuffer:null;Ee.bindFramebuffer(U.FRAMEBUFFER,me)}}},this.readRenderTargetPixelsAsync=async function(S,L,O,z,D,ee,le){if(!(S&&S.isWebGLRenderTarget))throw new Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let pe=Se.get(S).__webglFramebuffer;if(S.isWebGLCubeRenderTarget&&le!==void 0&&(pe=pe[le]),pe){const me=S.texture,Ae=me.format,Ce=me.type;if(!Fe.textureFormatReadable(Ae))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(!Fe.textureTypeReadable(Ce))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");if(L>=0&&L<=S.width-z&&O>=0&&O<=S.height-D){Ee.bindFramebuffer(U.FRAMEBUFFER,pe);const ge=U.createBuffer();U.bindBuffer(U.PIXEL_PACK_BUFFER,ge),U.bufferData(U.PIXEL_PACK_BUFFER,ee.byteLength,U.STREAM_READ),U.readPixels(L,O,z,D,Le.convert(Ae),Le.convert(Ce),0);const Ge=C!==null?Se.get(C).__webglFramebuffer:null;Ee.bindFramebuffer(U.FRAMEBUFFER,Ge);const je=U.fenceSync(U.SYNC_GPU_COMMANDS_COMPLETE,0);return U.flush(),await Qo(U,je,4),U.bindBuffer(U.PIXEL_PACK_BUFFER,ge),U.getBufferSubData(U.PIXEL_PACK_BUFFER,0,ee),U.deleteBuffer(ge),U.deleteSync(je),ee}else throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")}},this.copyFramebufferToTexture=function(S,L=null,O=0){S.isTexture!==!0&&(wn("WebGLRenderer: copyFramebufferToTexture function signature has changed."),L=arguments[0]||null,S=arguments[1]);const z=Math.pow(2,-O),D=Math.floor(S.image.width*z),ee=Math.floor(S.image.height*z),le=L!==null?L.x:0,pe=L!==null?L.y:0;T.setTexture2D(S,0),U.copyTexSubImage2D(U.TEXTURE_2D,O,0,0,le,pe,D,ee),Ee.unbindTexture()},this.copyTextureToTexture=function(S,L,O=null,z=null,D=0){S.isTexture!==!0&&(wn("WebGLRenderer: copyTextureToTexture function signature has changed."),z=arguments[0]||null,S=arguments[1],L=arguments[2],D=arguments[3]||0,O=null);let ee,le,pe,me,Ae,Ce,ge,Ge,je;const Qe=S.isCompressedTexture?S.mipmaps[D]:S.image;O!==null?(ee=O.max.x-O.min.x,le=O.max.y-O.min.y,pe=O.isBox3?O.max.z-O.min.z:1,me=O.min.x,Ae=O.min.y,Ce=O.isBox3?O.min.z:0):(ee=Qe.width,le=Qe.height,pe=Qe.depth||1,me=0,Ae=0,Ce=0),z!==null?(ge=z.x,Ge=z.y,je=z.z):(ge=0,Ge=0,je=0);const gt=Le.convert(L.format),We=Le.convert(L.type);let xe;L.isData3DTexture?(T.setTexture3D(L,0),xe=U.TEXTURE_3D):L.isDataArrayTexture||L.isCompressedArrayTexture?(T.setTexture2DArray(L,0),xe=U.TEXTURE_2D_ARRAY):(T.setTexture2D(L,0),xe=U.TEXTURE_2D),U.pixelStorei(U.UNPACK_FLIP_Y_WEBGL,L.flipY),U.pixelStorei(U.UNPACK_PREMULTIPLY_ALPHA_WEBGL,L.premultiplyAlpha),U.pixelStorei(U.UNPACK_ALIGNMENT,L.unpackAlignment);const qt=U.getParameter(U.UNPACK_ROW_LENGTH),Xe=U.getParameter(U.UNPACK_IMAGE_HEIGHT),Lt=U.getParameter(U.UNPACK_SKIP_PIXELS),G0=U.getParameter(U.UNPACK_SKIP_ROWS),Et=U.getParameter(U.UNPACK_SKIP_IMAGES);U.pixelStorei(U.UNPACK_ROW_LENGTH,Qe.width),U.pixelStorei(U.UNPACK_IMAGE_HEIGHT,Qe.height),U.pixelStorei(U.UNPACK_SKIP_PIXELS,me),U.pixelStorei(U.UNPACK_SKIP_ROWS,Ae),U.pixelStorei(U.UNPACK_SKIP_IMAGES,Ce);const xn=S.isDataArrayTexture||S.isData3DTexture,et=L.isDataArrayTexture||L.isData3DTexture;if(S.isRenderTargetTexture||S.isDepthTexture){const Ht=Se.get(S),Mn=Se.get(L),wt=Se.get(Ht.__renderTarget),c0=Se.get(Mn.__renderTarget);Ee.bindFramebuffer(U.READ_FRAMEBUFFER,wt.__webglFramebuffer),Ee.bindFramebuffer(U.DRAW_FRAMEBUFFER,c0.__webglFramebuffer);for(let u0=0;u0<pe;u0++)xn&&U.framebufferTextureLayer(U.READ_FRAMEBUFFER,U.COLOR_ATTACHMENT0,Se.get(S).__webglTexture,D,Ce+u0),S.isDepthTexture?(et&&U.framebufferTextureLayer(U.DRAW_FRAMEBUFFER,U.COLOR_ATTACHMENT0,Se.get(L).__webglTexture,D,je+u0),U.blitFramebuffer(me,Ae,ee,le,ge,Ge,ee,le,U.DEPTH_BUFFER_BIT,U.NEAREST)):et?U.copyTexSubImage3D(xe,D,ge,Ge,je+u0,me,Ae,ee,le):U.copyTexSubImage2D(xe,D,ge,Ge,je+u0,me,Ae,ee,le);Ee.bindFramebuffer(U.READ_FRAMEBUFFER,null),Ee.bindFramebuffer(U.DRAW_FRAMEBUFFER,null)}else et?S.isDataTexture||S.isData3DTexture?U.texSubImage3D(xe,D,ge,Ge,je,ee,le,pe,gt,We,Qe.data):L.isCompressedArrayTexture?U.compressedTexSubImage3D(xe,D,ge,Ge,je,ee,le,pe,gt,Qe.data):U.texSubImage3D(xe,D,ge,Ge,je,ee,le,pe,gt,We,Qe):S.isDataTexture?U.texSubImage2D(U.TEXTURE_2D,D,ge,Ge,ee,le,gt,We,Qe.data):S.isCompressedTexture?U.compressedTexSubImage2D(U.TEXTURE_2D,D,ge,Ge,Qe.width,Qe.height,gt,Qe.data):U.texSubImage2D(U.TEXTURE_2D,D,ge,Ge,ee,le,gt,We,Qe);U.pixelStorei(U.UNPACK_ROW_LENGTH,qt),U.pixelStorei(U.UNPACK_IMAGE_HEIGHT,Xe),U.pixelStorei(U.UNPACK_SKIP_PIXELS,Lt),U.pixelStorei(U.UNPACK_SKIP_ROWS,G0),U.pixelStorei(U.UNPACK_SKIP_IMAGES,Et),D===0&&L.generateMipmaps&&U.generateMipmap(xe),Ee.unbindTexture()},this.copyTextureToTexture3D=function(S,L,O=null,z=null,D=0){return S.isTexture!==!0&&(wn("WebGLRenderer: copyTextureToTexture3D function signature has changed."),O=arguments[0]||null,z=arguments[1]||null,S=arguments[2],L=arguments[3],D=arguments[4]||0),wn('WebGLRenderer: copyTextureToTexture3D function has been deprecated. Use "copyTextureToTexture" instead.'),this.copyTextureToTexture(S,L,O,z,D)},this.initRenderTarget=function(S){Se.get(S).__webglFramebuffer===void 0&&T.setupRenderTarget(S)},this.initTexture=function(S){S.isCubeTexture?T.setTextureCube(S,0):S.isData3DTexture?T.setTexture3D(S,0):S.isDataArrayTexture||S.isCompressedArrayTexture?T.setTexture2DArray(S,0):T.setTexture2D(S,0),Ee.unbindTexture()},this.resetState=function(){R=0,A=0,C=null,Ee.reset(),Ze.reset()},typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return i0}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(e){this._outputColorSpace=e;const t=this.getContext();t.drawingBufferColorspace=He._getDrawingBufferColorSpace(e),t.unpackColorSpace=He._getUnpackColorSpace()}}class Ka extends St{constructor(){super(),this.isScene=!0,this.type="Scene",this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new l0,this.environmentIntensity=1,this.environmentRotation=new l0,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}copy(e,t){return super.copy(e,t),e.background!==null&&(this.background=e.background.clone()),e.environment!==null&&(this.environment=e.environment.clone()),e.fog!==null&&(this.fog=e.fog.clone()),this.backgroundBlurriness=e.backgroundBlurriness,this.backgroundIntensity=e.backgroundIntensity,this.backgroundRotation.copy(e.backgroundRotation),this.environmentIntensity=e.environmentIntensity,this.environmentRotation.copy(e.environmentRotation),e.overrideMaterial!==null&&(this.overrideMaterial=e.overrideMaterial.clone()),this.matrixAutoUpdate=e.matrixAutoUpdate,this}toJSON(e){const t=super.toJSON(e);return this.fog!==null&&(t.object.fog=this.fog.toJSON()),this.backgroundBlurriness>0&&(t.object.backgroundBlurriness=this.backgroundBlurriness),this.backgroundIntensity!==1&&(t.object.backgroundIntensity=this.backgroundIntensity),t.object.backgroundRotation=this.backgroundRotation.toArray(),this.environmentIntensity!==1&&(t.object.environmentIntensity=this.environmentIntensity),t.object.environmentRotation=this.environmentRotation.toArray(),t}}class ff extends Nn{static get type(){return"PointsMaterial"}constructor(e){super(),this.isPointsMaterial=!0,this.color=new ke(16777215),this.map=null,this.alphaMap=null,this.size=1,this.sizeAttenuation=!0,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.alphaMap=e.alphaMap,this.size=e.size,this.sizeAttenuation=e.sizeAttenuation,this.fog=e.fog,this}}const ua=new st,qr=new Ua,ai=new Si,oi=new F;class ha extends St{constructor(e=new kt,t=new ff){super(),this.isPoints=!0,this.type="Points",this.geometry=e,this.material=t,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}raycast(e,t){const n=this.geometry,r=this.matrixWorld,s=e.params.Points.threshold,o=n.drawRange;if(n.boundingSphere===null&&n.computeBoundingSphere(),ai.copy(n.boundingSphere),ai.applyMatrix4(r),ai.radius+=s,e.ray.intersectsSphere(ai)===!1)return;ua.copy(r).invert(),qr.copy(e.ray).applyMatrix4(ua);const a=s/((this.scale.x+this.scale.y+this.scale.z)/3),l=a*a,u=n.index,f=n.attributes.position;if(u!==null){const d=Math.max(0,o.start),m=Math.min(u.count,o.start+o.count);for(let g=d,M=m;g<M;g++){const p=u.getX(g);oi.fromBufferAttribute(f,p),da(oi,p,l,r,e,t,this)}}else{const d=Math.max(0,o.start),m=Math.min(f.count,o.start+o.count);for(let g=d,M=m;g<M;g++)oi.fromBufferAttribute(f,g),da(oi,g,l,r,e,t,this)}}updateMorphTargets(){const t=this.geometry.morphAttributes,n=Object.keys(t);if(n.length>0){const r=t[n[0]];if(r!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let s=0,o=r.length;s<o;s++){const a=r[s].name||String(s);this.morphTargetInfluences.push(0),this.morphTargetDictionary[a]=s}}}}}function da(i,e,t,n,r,s,o){const a=qr.distanceSqToPoint(i);if(a<t){const l=new F;qr.closestPointToPoint(i,l),l.applyMatrix4(n);const u=r.ray.origin.distanceTo(l);if(u<r.near||u>r.far)return;s.push({distance:u,distanceToRay:Math.sqrt(a),point:l,index:e,face:null,faceIndex:null,barycoord:null,object:o})}}typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:Kr}}));typeof window<"u"&&(window.__THREE__?console.warn("WARNING: Multiple instances of Three.js being imported."):window.__THREE__=Kr);const pf=[-.603,-.452,.215,.175,.351,.578,-.604,-.521,-.036,-.056,.892,-.364,-.524,.643,-.381,-.579,.552,-.055,-.152,-.457,.631,.006,.983,-.844,-.132,-.473,.628,.384,-.807,-.177,.69,.087,-.678,.337,.511,.411,-.31,.192,.576,-.717,-.17,-.199,.705,.124,-.419,-.346,.682,-.879,-.251,-.821,-.464,.606,.5,-.604,-.072,-.276,.697,-.685,.009,-.548,.331,.606,.342,-.206,-.16,.677,.257,-.791,-.617,.669,-.298,.265,-.465,.707,-.005,-.313,.712,-.805,.406,.066,.554,.37,-.639,-.864,.251,.649,.355,-.611,-.343,-.642,-.149,-.893,-.18,.001,-.914,-.218,-.537,-.481,-.718,.317,-.811,.093,.586,-.326,-.849,-.38,-.221,.605,-.137,.804,-.582,.204,-.411,.644,-.477,-.52,-.845,.65,.201,-.867,-.512,-.569,-.596,.684,.24,-.531,.185,.699,.338,.703,.162,-.163,.452,-.746,-.293,-.662,.3,-.49,-.623,.419,.052,-.509,.582,.143,.597,.364,.184,-.563,-.018,.434,-.327,-.75,.207,-.028,-.147,.719,.537,.576,-.799,.693,-.257,-.457,.35,.715,.2,.075,-.097,.714,-.665,.339,-.108,.29,.865,-.245,.167,.824,-.718,.312,-.782,.185,.282,.866,-.208,.028,-.921,-.167,.052,.911,-.621,-.186,-.876,-.039,-.696,.186,-.092,.106,-.825,.216,-.196,.771,-.482,.633,-.504,.07,-.147,-.836,.144,-.201,-.808,-.578,-.609,-.372,.304,.657,-.118,-.824,.438,-.705,.18,.674,-.145,-.708,.411,-.714,.199,.512,-.532,-.715,-.385,.785,-.064,-.031,.884,-.401,-.381,-.782,-.07,.116,.556,.492,-.263,-.641,.431,.198,-.781,-.7,.125,.557,.488,-.6,.032,.368,-.105,-.005,.695,-.182,.445,.537,.362,.024,.594,-.607,.466,-.537,-.523,-.557,-.587,.046,.952,-.856,-.141,-.697,.403,-.265,.333,.546,-.477,-.505,-.884,.658,.341,.055,-.382,-.013,.591,-.238,.768,.228,.035,.932,-.636,.659,.219,-.794,-.145,.903,-.278,.224,.785,.203,.585,.518,-.755,.747,-.05,-.058,-.55,.601,-.059,.086,-.801,-.698,.587,-.362,.375,-.651,.377,-.44,.142,-.531,.586,-.508,.585,-.757,.663,.102,-.844,-.703,-.018,.137,-.65,-.404,-.386,-.144,.797,-.483,.549,.627,-.211,.257,.872,-.182,-.148,.784,-.526,-.381,.31,.486,.385,-.777,.086,-.299,.721,-.693,-.226,-.813,-.538,.46,-.058,.545,.008,-.917,-.197,.498,-.282,.518,.04,.884,-.403,-.524,.609,-.446,-.104,-.62,.518,.143,-.738,.355,.699,.132,-.532,-.719,-.139,-.103,-.278,.831,.024,.432,.254,.478,.086,.932,-.709,.284,-.842,.049,.601,.515,-.443,.292,-.376,.624,.109,-.823,-.592,-.278,.824,.068,.283,-.795,.185,.493,.66,-.46,-.689,-.323,-.111,.103,-.871,-.448,.221,.813,.152,-.149,-.405,.65,-.212,-.794,-.631,.367,-.159,.618,-.621,.463,-.308,.565,.515,.1,.596,.531,-.39,.692,.239,-.309,-.561,.239,.345,-.583,-.56,-.026,-.165,-.826,-.53,-.365,-.414,.57,-.184,-.76,-.776,.246,.75,-.626,-.539,-.536,-.584,.002,.504,.541,.388,-.799,-.03,-.7,.172,-.159,.496,-.64,.22,-.113,.388,.579,.098,-.915,-.216,-.541,-.613,-.346,.63,-.434,.232,.605,-.559,.065,.614,.445,-.775,-.478,-.104,.53,-.16,-.656,.461,.38,-.058,.6,.425,-.78,-.209,-.09,.735,.348,.325,.745,.18,-.219,-.432,.625,.261,.873,-.239,.316,-.589,.478,.025,-.889,.044,-.235,-.86,-.249,.659,-.013,.307,-.519,.589,-.546,-.703,.154,-.15,.727,-.003,-.344,-.372,.803,-.159,.165,.689,.359,-.471,-.708,-.228,.593,-.391,-.71,.645,.402,-.701,.019,.912,-.172,.087,.901,-.664,.656,.355,-.709,.636,-.422,.229,-.698,.095,-.287,.287,-.749,.268,-.56,.261,.335,-.55,-.445,-.721,.702,-.123,.201,.047,.561,.502,.062,.274,.632,-.636,-.445,-.37,.579,.573,-.225,-.041,.662,.426,.248,.678,.332,.451,-.711,.139,.085,.908,-.162,-.431,.705,-.449,-.466,-.714,-.064,.735,-.026,-.294,-.716,.04,-.033,.6,.268,.254,-.671,.144,-.609,-.161,.865,-.364,-.276,-.829,.017,-.08,-.043,.707,.677,.304,-.293,-.581,.259,.304,.673,.286,-.678,-.669,.301,-.404,.674,-.024,-.824,-.268,.261,.572,.368,-.768,-.501,-.72,-.078,.006,-.052,-.847,-.523,.22,-.836,-.498,.501,-.572,-.663,-.515,-.613,-.466,-.168,-.828,-.519,.218,-.861,.085,-.689,.042,-.481,-.143,.839,-.784,-.429,-.496,.455,-.42,-.704,-.538,.219,-.549,.547,-.663,-.332,-.419,-.398,-.123,.597,-.313,-.703,-.759,.385,.591,.302,.161,.032,.68,.614,-.525,-.373,-.362,.717,.191,-.281,.844,-.048,-.583,.488,-.724,.394,-.327,.583,-.348,.807,-.05,-.233,-.049,.662,.489,.425,.323,.69,-.099,.255,-.623,.428,.038,-.646,.384,-.509,.012,-.827,-.598,-.098,.9,-.075,.24,.608,.403,.423,-.56,.429,-.639,.429,-.094,.691,-.398,-.086,.706,-.054,.179,-.144,.813,-.86,.144,-.03,.694,.078,.899,-.063,.627,.451,-.691,.609,-.571,-.015,-.57,.509,-.735,.395,-.704,.245,-.344,-.298,.615,-.621,.465,-.286,.432,.676,-.736,-.703,-.244,.008,-.655,-.078,-.677,.687,-.195,-.573,-.202,-.657,.443,.58,-.445,.326,.3,.781,.142,.712,-.161,.123,.053,.882,-.563,-.608,.401,.149,-.641,.024,-.841,.176,.822,-.424,.35,.715,-.715,.229,-.873,-.314,.423,.538,.313,-.312,-.441,.584,-.205,-.862,-.316,-.381,.249,.514,-.241,-.721,-.851,.538,-.55,-.594,-.47,.725,-.286,.41,-.703,.229,-.177,.769,.259,-.251,-.822,.092,.708,.066,-.509,-.024,.168,.667,.112,.845,-.425,-.245,-.809,.141,.305,-.048,.636,.22,-.725,.355,-.659,-.022,-.707,-.652,.305,-.641,-.669,.181,-.633,-.595,.425,-.8,-.237,.744,-.639,-.001,-.146,.718,-.112,.472,.546,-.465,.696,.036,-.671,.291,-.415,.576,-.245,.444,-.102,-.713,.391,.318,.779,.126,.129,.909,-.259,.162,.795,.232,.636,-.37,.28,.692,-.258,.209,-.67,.314,-.036,-.196,-.786,.231,-.674,-.021,-.619,-.204,.877,-.056,.493,.462,.288,.292,.845,-.046,-.627,.457,-.187,.507,-.68,.085,.191,.48,.513,-.329,.782,-.408,.483,-.708,.048,-.68,-.253,-.43,-.494,.619,-.504,-.68,-.36,-.204,-.559,-.612,-.124,.355,-.697,-.733,.177,-.897,-.11,-.678,.184,-.428,-.453,-.645,.241,-.718,-.032,.044,.659,.117,.242,-.661,-.155,-.574,.626,.477,-.243,.344,-.667,-.841,-.331,.067,.601,-.572,.302,.297,-.004,.913,-.174,-.376,-.683,-.676,.594,.545,-.208,.58,-.285,.431,.433,-.759,.031,-.181,.887,-.289,.514,-.497,.386,.72,.084,-.117,-.222,.063,.646,-.604,-.445,-.527,.408,-.699,.242,-.648,-.347,.227,.166,-.811,.236,-.587,.533,-.014,.271,.781,.168,.68,.301,-.196,-.191,-.046,.675,-.142,.801,-.592,.446,-.686,-.582,-.597,.483,-.569,-.286,.787,-.416,-.669,.184,-.643,-.417,-.752,-.22,.67,.182,-.777,.72,-.262,-.033,-.639,.019,.309,-.165,-.762,-.791,.03,.909,-.133,.465,.097,.498,-.554,-.472,-.673,-.015,.899,-.888,-.487,-.506,-.842,-.364,-.467,.537,.487,-.722,-.22,-.193,.574,.453,.18,-.8,-.645,-.382,-.785,-.121,-.651,.184,-.766,.735,-.115,-.255,-.5,-.361,.476,-.568,.58,-.355,-.718,.014,-.098,-.647,-.013,-.825,-.679,.055,-.565,.701,.104,-.563,.041,.983,-.822,.611,.502,-.421,-.684,.03,-.536,-.659,.256,-.679,-.7,.117,.019,.555,.18,.382,-.288,-.742,.266,.475,.674,.053,.24,-.533,.552,.71,-.295,-.241,.58,.299,.268,-.112,-.235,.696,.256,-.877,-.251,-.449,-.697,-.455,-.107,.891,-.832,.235,.753,-.867,-.302,.847,-.278,-.437,-.579,-.822,-.59,.543,-.159,.508,-.7,-.039,.603,.526,-.178,.532,.537,-.865,.349,.037,.6,-.655,.108,-.752,.593,.252,.277,-.044,.974,-.751,-.565,-.524,.195,.404,-.78,-.346,.692,-.131,.25,.28,-.85,-.343,-.426,-.692,-.555,.033,-.759,.341,-.611,-.478,.118,-.522,-.561,.249,-.139,.845,-.747,-.652,.345,-.538,-.689,-.243,.152,.73,-.158,-.02,.357,-.778,-.483,-.125,-.798,-.69,-.456,-.028,.539,-.58,.531,-.425,-.134,.82,-.869,.307,-.84,-.343,.519,-.527,-.706,-.042,-.678,.454,.529,-.622,.183,-.002,-.925,-.106,-.516,.595,-.517,.144,-.891,-.322,-.661,-.19,.282,-.518,.367,.335,-.027,-.536,.594,-.717,-.15,-.167,.099,.911,-.278,.01,.847,.155,-.626,-.195,-.712,-.161,.596,.45,.275,.488,.469,-.323,-.818,-.196,.355,-.596,.441,-.715,-.236,-.211,-.472,.589,-.859,-.36,-.667,-.771,.181,.006,.678,-.039,.553,.508,-.645,-.097,-.71,-.357,.777,.09,-.521,-.647,-.289,.392,-.736,-.575,.323,-.422,.586,.591,.545,-.372,-.705,-.138,.106,.282,.754,.204,.668,.226,-.747,-.572,.452,.161,-.696,-.094,.162,.518,-.66,.108,-.294,.5,.456,-.61,.411,-.758,-.549,.08,.419,-.487,.57,.198,.731,-.014,-.186,.576,-.613,.002,-.265,.798,-.408,-.645,.362,.047,-.532,-.478,.343,-.107,.56,.491,-.352,-.651,-.873,.585,-.428,-.68,-.689,.128,-.355,.646,.019,.314,.41,-.79,-.179,.027,-.907,-.264,.672,.263,-.702,-.394,-.771,-.194,-.629,.328,-.788,.007,.394,.588,.538,.344,.313,.587,.476,.089,-.126,.848,.126,.714,-.283,.012,.7,-.086,-.62,-.281,-.85,-.152,-.585,-.488,-.507,.667,.343,-.168,.694,.168,-.495,-.05,-.44,.65,-.646,.126,-.806,-.197,.607,.429,.656,.4,-.322,-.612,-.193,-.796,-.572,-.559,.059,-.668,.329,-.096,.03,-.824,-.614,.088,.665,.414,.3,-.797,-.523,.177,-.904,-.164,-.635,.008,-.869,.224,.085,.652,-.144,.897,-.316,.123,.683,.386,-.407,.344,.454,.293,.713,.257,.386,-.53,.489,-.574,-.585,-.185,-.374,.724,.17,.161,.373,.574,-.321,.832,-.095,.585,.533,-.69,-.358,.821,-.225,.242,.437,.516,.238,-.883,-.131,.668,-.452,-.031,.652,-.461,.073,.175,.817,-.851,-.718,-.137,-.003,.256,-.484,.581,-.591,-.294,-.766,.275,.743,-.769,-.179,-.522,.589,.673,.194,-.746,-.639,.408,-.507,-.236,-.825,-.468,.452,.623,-.885,-.189,-.685,.407,-.038,-.691,.435,-.249,.835,.072,.588,-.608,-.209,.442,.648,-.847,.242,.77,.213,.483,-.616,-.624,.487,-.487,.424,-.663,.237,-.646,-.5,.425,.323,.69,.074,-.682,-.64,.419,-.355,.666,-.47,-.144,.591,.551,-.293,-.403,.262,.492,-.715,-.001,-.2,.593,.202,.313,-.157,.842,.129,-.696,.192,-.179,.589,.546,-.095,-.584,-.188,.422,-.038,.12,.677,-.42,-.53,.436,.204,-.863,-.401,.439,.749,-.359,.687,.25,-.492,-.178,.782,-.474,-.331,.089,.596,.126,.084,.677,.256,.854,-.005,.657,.287,.11,-.101,.863,-.644,-.326,-.82,-.164,.368,-.177,.617,-.635,-.475,-.246,-.509,-.674,-.141,-.003,-.885,-.395,-.2,-.873,-.252,-.528,.629,-.023,.28,.735,-.621,-.245,-.842,.045,.551,-.415,-.856,-.625,-.468,-.362,-.666,.062,-.677,.326,.671,.275,.665,.355,-.57,.026,.909,-.32,.515,-.593,.269,.064,.199,.655,.026,.868,.102,.723,-.193,0,-.244,-.499,.581,-.135,-.535,.59,.246,-.503,.572,-.649,.397,-.134,.227,.868,-.075,-.676,.134,-.535,-.186,-.55,.565,-.115,-.039,.699,.12,.825,-.563,.119,.549,.495,-.674,.127,.177,-.301,.038,.622,.391,-.804,-.228,.539,-.452,-.807,.711,.062,-.466,-.718,.038,-.062,-.614,-.379,-.585,-.704,.109,-.202,.724,-.255,-.153,-.561,-.185,.449,-.048,-.801,-.718,.596,-.482,.259,-.049,-.808,-.695,-.41,.769,-.106,-.278,.858,-.286,-.632,-.18,-.678,.583,.326,.243,.7,.121,.098,-.614,-.506,-.095,.636,-.424,.223,-.188,-.831,-.489,-.37,-.79,-.215,.658,.102,-.866,-.191,.084,.651,-.192,-.87,-.017,.681,-.236,.269,-.661,-.28,.24,.552,.612,-.402,.577,-.584,-.392,.713,.097,.043,.603,.527,-.299,-.589,.524,-.383,-.081,-.851,-.501,.433,-.65,-.678,-.652,.164,.224,-.163,.697,.37,-.455,-.054,.544,-.254,.74,-.789,-.607,-.177,-.881,-.714,-.101,-.348,.739,-.128,-.163,-.55,.499,.153,-.241,.121,.626,-.072,-.774,-.827,-.281,.105,.616,.606,-.262,-.854,-.473,-.709,-.085,.737,-.136,-.048,-.175,.891,-.126,.711,.043,-.505,-.277,.856,-.132,-.636,-.294,-.595,.53,-.622,-.472,-.522,-.383,.438,.41,.526,.338,.596,-.181,.425,-.288,-.363,.628,.117,-.657,.468,.574,.554,-.562,.569,-.639,-.189,-.036,.296,.619,.148,-.869,-.43,.499,.581,.158,-.544,-.39,-.88,.666,.348,.014,-.398,-.663,.292,.398,.756,-.413,-.645,.341,-.642,-.661,-.394,-.021,-.424,-.659,-.639,-.596,.115,.347,.401,-.736,.159,.131,-.822,-.588,.625,-.213,-.833,.005,-.802,-.719,-.563,-.09,.445,.688,.295,-.449,.708,.141,-.168,.666,.353,-.568,-.622,.472,-.078,-.05,.523,.523,.433,-.068,.568,-.655,.364,-.286,.295,.73,-.58,-.664,-.315,-.442,-.688,-.335,-.224,-.324,.832,-.282,.313,-.658,.397,.356,.69,.224,-.15,.693,.377,.435,-.067,.567,.276,-.802,-.55,.094,-.642,.489,.707,-.317,-.166,.692,-.39,-.045,.208,-.848,-.468,-.022,.403,.584,.658,.301,.09,-.191,.758,-.564,.571,.563,-.018,.283,.568,.411,.328,-.728,.272,.422,-.708,-.585,-.071,-.783,-.786,.624,.328,-.871,-.53,-.648,-.205,-.561,.558,.042,-.282,-.43,.602,-.441,.648,-.582,.702,.127,-.453,.584,.525,-.734,.589,.396,.179,.601,-.485,.239,-.58,.438,-.832,.429,.775,-.229,-.509,-.538,-.697,-.256,-.725,-.793,-.483,-.693,-.054,.208,-.644,.467,.119,-.506,.606,.519,.619,-.655,.078,-.428,.655,.359,-.809,-0,.248,.766,-.504,.411,.731,.08,-.174,-.348,.665,.649,.004,.317,-.051,.879,.073,-.504,.689,-.301,-.147,-.893,-.176,.683,.284,-.133,-.303,.714,-.626,.611,.033,.368,-.697,-.229,.119,-.576,-.295,-.865,-.304,.747,.205,.212,-.866,.053,-.147,-.879,-.315,.49,.658,.039,-.463,-.714,-.243,-.383,-.76,-.409,-.427,.757,-.117,-.613,-.302,-.672,-.111,.875,-.838,.265,.422,.511,.683,.116,-.716,.674,.271,.049,.463,-.487,.449,.488,.636,-.764,-.279,-.647,.409,-.664,.331,-.203,-.701,-.253,-.002,-.647,-.02,.312,-.305,-.104,.645,.358,-.772,-.509,-.671,-.095,.256,.189,.799,-.454,.561,-.466,.337,-.41,-.43,.524,-.621,.469,-.209,.495,-.585,-.651,.516,.682,-.299,-.641,-.078,-.814,-.667,.205,-.609,-.396,.422,.428,.118,-.567,.559,-.546,-.03,.457,.467,.648,-.795,-.375,-.638,-.856,-.706,.009,.114,.672,-.409,.063,.736,-.151,-.101,-.038,-.88,-.416,.314,-.399,.602,.18,-.585,.531,.199,-.669,.435,-.09,-.83,.183,.655,-.294,-.654,.683,-.093,.275,-.113,.905,-.127,.677,.303,-.231,.639,.429,-.674,.678,-.026,-.801,-.201,-.778,.246,-.661,.044,-.705,-.097,.858,-.621,.371,-.172,.616,.207,.138,.646,.664,-.344,-.538,.347,-.813,.012,-.171,-.195,.685,.032,.962,-.688,.678,.303,-.141,.221,-.027,.671,-.28,-.698,-.865,-.63,-.435,.132,-.075,.85,-.481,.64,-.469,.126,.646,.431,-.114,.146,-.896,-.056,.077,-.098,.714,.164,.872,.035,-.096,-.349,.678,.699,-.352,-.204,.433,.715,.072,-.578,-.552,.056,.336,.698,-.881,.71,.048,-.512,.562,-.063,.45,-.35,-.767,-.486,.709,.073,-.45,.57,-.499,-.608,.532,-.369,.451,.131,.863,.079,.314,.184,.58,.681,.333,-.382,-.116,.733,.346,.398,.75,.059,.699,.193,-.049,-.678,.006,-.601,-.386,.053,.572,.155,.847,-.397,.677,-.422,-.154,-.319,.677,.288,-.638,.373,.067,-.493,-.398,.462,.171,-.782,.283,-.662,.35,-.076,.675,.309,-.245,-.631,-.43,.141,-.581,.508,-.591,.067,-.904,-.282,-.462,.542,.278,-.501,.097,.469,.077,-.401,.667,.595,.521,-.64,-.616,.362,.175,-.463,.732,-.278,.689,.255,-.623,.584,-.594,-.314,.043,.87,-.514,-.064,-.703,.413,-.461,-.698,-.407,.048,-.177,.715,-.674,-.342,.079,.741,-.103,-.014,-.647,.389,-.462,-.605,.481,.038,.12,.906,-.162,.663,.381,-.02,.103,.911,-.223,.701,-.356,-.093,-.279,-.805,.105,.73,-.149,-0,-.276,.736,-.524,-.679,.197,-.284,-.312,.653,.319,.665,.36,-.115,.666,.34,-.673,-.498,.61,-.675,-.653,.38,-.196,.277,-.783,.212,.64,-.121,-.876,-.572,-.498,.229,.427,.776,-.226,-.455,.619,-.833,.059,.547,.51,.135,.902,-.149,-.657,-.126,-.622,.674,-.263,-.562,-.559,.507,-.787,-.52,.002,.473,.346,-.649,.383,.488,-.696,.088,.241,.062,.645,-.607,.476,-.452,-.091,.891,.004,.711,-.305,.018,-.318,.844,-.192,.614,-.305,-.765,-.628,.436,.003,.732,-.057,-.379,.582,.518,-.772,-.56,.53,-.715,-.623,.462,-.243,.008,.986,-.727,.322,-.838,-.308,.528,-.609,.212,-.46,.036,.52,-.105,-.88,.051,-.063,.907,-.108,.288,-.86,-.27,-.139,.793,-.504,.452,-.694,.184,-.337,.702,-.812,.158,.793,-.554,-.261,-.399,.626,-.679,.212,.102,-.717,-.171,-.15,.357,-.059,.612,-.695,.09,.108,-.404,-.652,-.703,.676,.149,.185,-.086,-.221,.705,.708,-.317,-.128,.703,-.158,.179,.525,.623,.01,-.63,.028,.322,-.283,.333,.537,-.478,.335,.401,.086,-.84,.182,.7,.194,-.339,-.426,.215,.49,-.688,-.07,-.494,-.473,.325,.409,.611,-.024,.385,-.387,-.734,.159,.14,-.787,-.72,-.701,-.232,.072,.354,-.504,.524,-.635,-.182,-.66,-.543,-.621,-.028,.444,.316,.437,-.412,.727,.1,.256,.857,-.035,-.336,.447,.458,.147,.879,-.823,.172,-.879,.027,.538,.607,-.001,.718,.097,-.154,-.416,-.175,.583,.712,-.147,-.47,.243,.791,.175,-.708,.019,.083,-.418,.136,.525,-.089,.912,-.201,.546,.491,.177,.656,-.401,-.484,.717,-.011,-.499,.418,-.67,.292,-.535,-.561,-.512,.144,.887,-.819,.303,-.721,-.762,-.357,.698,-.786,.653,.404,-.161,-.058,-.888,.049,.658,-.486,-.061,.63,.453,-.564,.677,.276,.025,-.228,.719,.309,.63,.314,-.853,.597,.17,.323,-.586,-.49,.198,-.049,.643,.441,-.668,-.078,-.621,.546,-.65,.012,.677,-.19,.292,.267,.763,-.496,-.099,.256,.627,.698,.192,-.028,-.042,.589,.489,-.079,-.885,.053,.707,-.148,-.505,-.393,.783,-.348,-.625,.399,.077,.663,.354,-.676,.017,-.825,.217,-.083,.89,-.36,.618,-.547,-.259,.624,.359,-.835,-.462,-.677,.112,.601,.225,.282,.682,.09,-.73,.066,-.767,-.863,-.695,.211,-.148,-.619,-.449,-.459,-.568,.561,-.4,-.658,-.225,-.535,.049,.913,-.622,.126,.877,-.857,.338,-.801,-.416,-.64,-.06,-.851,-.501,.359,.363,.483,.237,.437,-.487,.657,.074,-.416,.757,-.374,.458,.643,-.828,-.717,-.05,-.232,-.147,-.778,-.75,.079,-.189,.712,-.603,.339,.218,-.541,.564,-.602,.692,.237,-.288,.121,-.039,.7,.651,.402,-.585,.675,.308,-.559,.154,.794,-.545,.633,-.203,-.813,-.131,-.519,.601,-.328,-.793,.056,.523,-.669,.049,-.253,.045,.64,-.04,.796,.263,-.17,.792,-.661,.7,-.026,.19,.623,-.274,.37,-.392,.682,-.792,-.256,.604,.4,.175,.82,-.742,-.681,.159,.127,-.61,.48,.013,-.399,.03,.569,-.605,-.358,-.645,-.325,-.785,.094,-.107,.174,.654,.115,-.267,.701,.486,-.724,-.045,-.213,.524,.482,.589,-.583,.067,-.705,.067,.044,-.708,.036,-.246,.622,-.375,-.66,-.01,-.042,.713,.508,.548,.187,.683,.168,-.668,.157,-.747,-.887,-.065,.203,.65,-.726,-.069,-.137,.674,-.066,-.805,.447,-.499,.455,-.594,-.445,.249,-.089,-.849,-.505,-.421,.755,-.028,.68,-.158,-.642,-.301,-.723,-.715,-.316,-.706,-.737,-.572,-.499,.226,-.649,.393,-.345,.628,.046,.338,-.55,-.407,-.803,-.681,.113,-.497,.42,-.18,.584,.28,-.677,.388,.553,.589,-.464,.323,-.811,.078,-.31,.736,-.5,-.492,-.567,.302,-.208,-.552,.555,.547,.551,-.812,.507,.675,-.11,.547,.552,.088,-.351,-.516,.506,-.048,.898,-.009,-.448,.685,.106,-.6,.494,-.418,.648,.42,-.038,.69,.223,-.488,-.079,.869,-.601,.175,-.748,-.847,.686,.245,-.505,.4,-.798,-.248,.429,-.463,.499,-.656,.26,-.714,.473,-.169,.543,.317,-.803,.128,-.264,-.599,.484,-.669,-.371,.033,-.227,.805,.171,-.167,.361,.576,.336,.19,.566,.67,-.32,-.549,-.711,-.233,-.292,.177,-.797,-.658,.51,.583,.133,-.687,.107,.131,-.084,.848,-.465,.336,.84,-.268,-.278,.774,-.441,-.681,.251,.019,.526,-.689,-.086,.354,-.566,.477,.01,.957,-.67,-.411,-.511,.459,-.362,-.569,.451,-.509,.266,.399,-.274,.823,-.364,-.724,-.075,-.173,-.065,.878,-.589,.457,.338,.413,.575,.584,-.339,.089,.929,-.855,.496,-.602,.29,.736,-.007,-.015,-.583,-.276,.404,-.143,.817,-.657,-.532,-.45,.371,.321,-.81,-.417,-.717,.057,-.119,.155,-.58,.54,.661,-.303,.28,-.118,.895,-.785,-.565,.577,-.376,.642,-.277,.333,.094,-.601,.53,.153,-.866,.095,-.698,.022,.141,-.223,.004,.658,-.006,.157,.673,-.033,.901,-.032,.667,.357,-.063,-.598,.186,.31,.09,.745,.327,.647,-.504,-.226,-.688,-.231,.178,-.717,-.205,-.196,.533,.574,-.809,.17,-.227,.694,-.295,.556,.416,-.57,-.449,-.652,.071,.946,-.707,-.699,-.042,.163,-.718,-.138,.002,.445,.728,-.019,-.21,.236,.609,.642,.039,.312,-.012,-.914,-.211,-.549,-.624,-.188,-.655,-.41,-.035,.676,.137,-.762,-.054,.164,.664,-.65,.276,.154,-.346,.793,.039,.545,-.596,.196,.697,-.021,.199,-.276,-.211,.654,-.549,.387,.272,.545,-.661,-.214,-.287,.821,.066,-.046,.883,.062,-.341,.71,-.731,.06,.907,-.125,.596,-.509,-.493,-.443,.696,-.444,-.256,-.79,-.582,.359,-.823,-.148,-.306,.72,.248,.406,.747,-.423,.716,.104,-.159,.051,-.861,-.481,-.696,.169,-.211,-.174,-.724,.353,.291,.784,.146,.022,.845,.159,.73,-.225,-.12,.674,-.013,.274,-.33,.822,-.306,.064,.92,-.66,.605,.514,-.077,-.088,.245,.632,.152,.748,.302,-.386,-.664,-.712,.094,.922,-.855,-.188,.882,-.072,-.683,-.346,-.168,-.623,.302,.214,.295,.053,.624,.703,.051,.145,-.694,.184,-.019,.69,-.168,.26,-.725,-.033,-.047,.577,.457,.145,-.442,.217,.475,.305,-.689,-.864,.664,-.195,-.694,-.641,-.405,-.434,-.3,.716,-.565,-.563,-.248,.438,.574,-.577,-.419,-.608,-.365,-.627,-.598,-.531,-.022,-.452,.041,.527,.695,-.184,.234,-.675,.232,-.293,-.056,.819,.218,-.578,.558,-.33,.133,-.898,-.052,-.224,-.692,.379,.573,-.392,-.783,-.718,-.118,-.183,-.383,.416,.441,-.298,-.761,-.622,-.605,-.083,.39,-.614,.414,-.728,-.242,.742,-.648,-.526,.582,-.598,.602,-.043,.405,-.626,.406,-.66,-.643,.346,-.68,-.631,.444,-.232,.144,.798,.234,-.683,-.24,.196,-.291,-.543,.523,-.309,-.737,-.666,.547,.543,.106,-.295,.206,.578,.441,.674,-.572,-.704,-.246,-.012,.701,.03,.173,-.621,.252,-.864,.528,-.553,-.623,-.646,.402,-.204,.318,.081,.607,.541,.368,.29,-.059,.895,.003,-.48,-.542,-.778,.703,-.171,-.503,-.657,-.354,.173,-.36,-.709,.252,.26,.219,.594,-.468,-.526,-.87,.72,-.074,.103,.734,-.195,-.146,-.601,-.512,.062,.551,-.605,.147,-.152,.733,.33,-.08,-.469,.635,-.661,.299,-.496,.419,.502,.35,.325,-.692,-.811,-.394,-.742,.082,-.676,-.064,.246,.402,-.536,.47,.712,-.229,.109,-.55,.624,-.256,.713,-.021,-.544,.099,.223,.642,-.423,.628,.237,.421,-.04,.571,.419,.668,-.84,-.204,.888,-.152,.127,-.692,.422,.154,-.541,.574,.476,-.529,.399,.646,.108,.277,.479,.679,.021,.172,-.508,.593,.316,.756,.169,-.577,.548,-.383,-.667,-.344,.124,-.419,.376,.431,.441,-.565,.404,.724,.063,-.039,.705,.155,-.109,-.514,.355,.349,-.2,.754,-.56,-.314,.73,.222,.495,-.677,.133,-.668,.312,-.421,.127,-.918,-.189,-.079,.872,-.61,.662,.154,.218,.682,.264,-.548,-.638,.346,.119,.446,-.588,-.777,-.605,-.005,.376,.611,.426,.095,.696,-.355,.027,-.187,-.493,.605,-.679,.276,-.105,-.316,-.565,.487,.74,-.138,-.196,-.186,-.829,-.498,.535,-.568,-.57,.559,-.424,-.782,.072,.746,.331,.559,-.444,.359,-.456,.541,.287,-.634,.134,.275,-.622,-.134,-.866,-.671,.225,-.489,-.648,.344,-.598,-.356,-.005,.607,.726,-.186,-.019,.671,.279,-.702,.368,.707,-.751,.624,-.516,-.329,.664,.351,-.651,-.435,-.742,-.075,-.628,-.252,-.652,.701,.114,-.507,-.419,.578,.294,.705,.166,-.271,-.677,.218,-.327,.632,.321,-.837,-.629,-.112,-.855,.494,.381,.351,-.679,-.344,-.046,.681,.242,.043,-.664,.071,-.686,-.519,.67,-.335,-.055,-.74,.358,-.516,.583,-.727,-.657,-.059,-.683,.119,-.397,.664,.405,-.739,.145,-.002,.912,-.166,.119,.885,-.703,-.407,.782,-.261,.662,.384,-.371,.065,-.848,.167,.711,.077,-.419,-.183,.885,-.101,.369,-.304,.603,.542,-.65,-.329,.551,-.399,.404,-.578,-.396,-.688,.281,.828,.066,-.448,-.658,-.583,-.538,.541,-.777,.505,-.335,.5,.405,-.738,.148,.041,.183,.662,-.693,-.32,-.148,-.227,.609,.413,-.476,-.582,-.688,.357,-.513,.518,.163,.88,-.013,-.183,-.613,.503,.27,-.867,-.072,.63,-.082,.372,.53,.656,-.212,-.108,-.822,-.587,-.038,.077,.688,-.349,.795,.014,.096,-.412,.661,-.457,.647,-.713,-.09,.934,-.823,.624,.102,.324,.632,.275,-.886,.495,-.39,.488,.504,-.497,-.843,.606,-.411,-.651,.381,-.8,-.007,-.412,-.674,-.631,-.387,.581,.325,-.663,-.111,-.613,-.699,.155,-.041,.635,-.225,-.782,-.036,.84,.177,.244,-.194,.673,-.686,-.022,.207,.258,-.645,.449,-.652,.267,.152,.521,.577,.117,.004,-.086,.719,-.338,.603,.345,-.656,-.086,-.664,-.47,-.692,-.389,.493,.692,-.094,.231,-.859,-.387,.68,.146,-.73,-.512,-.642,.046,.452,.666,-.635,.377,-.81,-.14,.028,-.774,.318,.696,-.156,-.572,-.578,.383,.225,.631,-.503,-.33,.708,-.332,-.021,.519,-.611,.23,.724,.008,.064,.342,-.71,.296,-.582,.489,-.73,.11,.906,-.162,-.637,-.463,-.296,-.578,-.353,-.735,.47,-.547,-.819,-.687,.156,-.277,-.652,-.424,-.31,-.295,-.709,.312,-.189,.879,-.314,-.717,-.046,-.307,-.26,-.656,.41,.319,.846,-.194,-.585,.503,-.59,-.69,.237,-.126,-.548,.599,-.401,-.519,.653,-.15,.103,.276,.624,-.586,.514,-.444,.157,.802,-.608,.606,-.261,.406,-.668,-.394,-.221,-.229,-.855,-.001,.709,-.302,-.256,-.014,-.921,-.08,-.371,-.577,.435,.102,.849,-.581,-.661,-.248,.264,-.15,.145,.653,-.683,.156,-.443,.356,.809,-.348,-.709,.022,-.274,-.326,.786,.129,-.642,.114,-.838,.643,-.173,-.819,.44,-.624,-.708,.303,-.724,.299,.312,.65,.311,-.642,.379,-.585,-.565,-.307,.419,-.312,-.821,-.235,-.65,.387,-.195,.161,-.828,-.563,-.337,.751,.169,.151,-.686,.426,-.684,.124,-.47,-.477,.594,-.831,-.008,.374,.595,-.477,.14,.474,-.119,.89,-.017,-.06,-.9,-.282,-.516,.615,-.454,-.406,.073,.553,.127,.766,.288,.658,.02,.291,.236,.759,-.672,.714,.112,-.331,.716,-.107,.105,.025,.644,.441,-.009,.942,-.655,.675,-.394,-.389,-.206,-.771,.259,.524,.046,.46,-.493,.696,-.346,-.48,.138,.472,.019,.911,-.161,-.191,.768,-.639,-.633,-.451,.058,.642,.443,-.338,.492,-.726,-.111,.47,-.563,-.762,.235,-.613,.491,.105,-.91,-.242,-.058,-.091,.715,.325,-.823,.011,-.106,.75,.32,.608,.377,.151,-.393,.191,.527,-.075,.85,-.525,.459,.553,.255,.146,.832,-.425,.413,-.432,.529,.394,-.68,-.705,-.076,-.374,.671,-.653,-.068,.304,-.214,.845,.077,.672,.232,-.707,-.647,.402,-.074,.651,.237,-.817,.457,-.495,.449,.707,-.246,.131,-.546,-.537,-.546,-.54,.631,-.354,-.389,-.774,-.19,-.624,-.058,.36,-.459,.606,-.852,-.211,-.864,-.29,.435,.679,-.549,.731,-.215,-.116,-.717,-.057,-.255,.624,-.384,-.641,.633,-.472,.147,.715,.082,.061,.028,-.216,.711,-.443,-.038,.551,-.332,.186,.566,-.419,.686,-.493,-.379,-.682,-.672,-.645,.08,-.81,-.555,-.606,-.277,-.106,.218,.64,-.687,.232,-.034,.531,.595,-.744,.378,-.786,-.397,.429,-.123,.58,.695,-.283,-.412,.208,-.811,-.596,-.148,.796,-.598,-.397,-.319,.579,-.662,-.35,.144,.574,-.388,-.788,.077,.6,.467,.696,.214,-.107,-.68,.261,-.202,.63,.469,-.235,-.332,.711,-.554,-.031,.373,.593,-.062,-.194,.714,.14,.194,.641,-.282,-.438,.598,-.459,-.535,-.885,-.717,-.173,-.099,-.266,.23,.584,.101,-.809,.25,-.671,.284,.013,-.671,-.126,-.559,-.716,-.093,-.332,-.614,.151,.303,-.246,-.658,.417,-.119,.89,-.77,-.152,-.892,-.183,-.673,-.201,.25,.582,-.624,-.139,.734,-.061,.034,-.38,.696,-.714,-.049,.899,-.017,-.408,-.605,-.836,.369,.342,.479,.372,.814,-.301,-.502,-.495,-.807,-.439,-.535,.41,.654,.401,-.006,.182,.813,-.75,-.476,-.085,.531,-.094,.86,.11,.35,.42,.453,.523,-.557,-.632,-.578,.486,.101,-.63,-.361,-.539,.266,-.454,.6,.348,.716,-.743,-.622,-.489,-.099,.034,.903,-.879,.437,.282,.46,.577,.523,-.775,-.071,-.738,.357,-.399,-.758,-.302,.445,-.275,.56,.738,-.065,-.164,-.366,.709,-.51,.58,.153,.356,.466,-.705,.116,.268,.062,.633,.589,.104,.37,-.667,-.001,-.67,.705,-.326,-.175,.051,-.711,.409,-.252,.628,.383,-.437,-.492,.451,-.348,.706,.225,-.699,.034,.126,-.697,.059,-.338,.409,-.7,-.63,-.685,.089,-.479,-.557,-.467,-.667,-.108,.827,-.561,-.633,-.361,-.524,-.673,.21,-.479,.701,-.322,-.32,.678,.342,-.383,.239,.645,.367,.365,-.052,.607,-.546,-.488,-.674,-.68,-.094,-.546,-.012,.751,.333,.451,-.755,-.241,-.19,-.869,-.298,-.642,.31,-.743,-.509,-.674,-.139,.249,-.85,-.402,.683,-.111,-.698,.09,.844,-.535,.707,.061,.12,-.049,-.799,-.727,.135,.808,-.551,.733,-.004,.018,-.194,-.817,-.549,.46,.712,-.019,-.424,-.749,-.068,-.221,-.827,.109,-.351,-.798,-.253,-.346,-.699,-.693,.473,-.13,.542,.704,-.334,-.235,-.712,.01,-.231,.273,-.121,.661,-.362,-.635,.372,.524,.627,-.473,-.147,-.815,.2,-.622,-.157,.369,-.661,-.414,-.218,.7,-.211,.18,.693,.22,-.138,-.435,-.737,-.229,.557,.614,-.325,-.222,-.859,-.011,.316,-.617,.444,.167,-.775,-.744,.299,-.829,-.393,.712,.017,-.535,.346,-.832,-.169,-.223,.763,.246,.214,-.844,.147,.67,-.286,-.586,.248,.659,.348,-.507,-.107,.504,.7,-.361,-.043,.722,-.191,-.373,.004,.666,.423,-.698,.141,-.23,.427,.611,.237,-.723,-.011,-.036,-.074,-.783,.28,.274,.773,.177,.231,-.655,.446,-.693,.052,-.423,-.608,-.391,-.591,-.677,.109,-.541,.578,-.378,.379,.653,.407,-.535,-.608,.444,-.687,-.274,.794,-.41,-.56,.536,-.663,.079,.406,.579,.7,.165,.037,.483,-.581,.339,-.042,.915,-.25,-.249,-.821,-.468,.198,-.844,.158,.29,-.813,-.475,-.54,.617,-.064,-.661,.193,-.718,.471,-.005,.522,-.482,-.543,-.765,.589,.462,.104,.683,-.403,-.256,-.468,-.648,.182,-.391,.776,-.019,-.312,.583,.382,-.649,.197,.208,.073,-.85,-.514,-.482,.678,-.402,.51,.52,.213,-.555,.545,-.664,.657,.339,.061,.247,.754,-.538,.272,.739,-.581,-.648,-.025,-.815,-.216,-.854,.048,.599,-.348,.365,-.424,.654,.197,.369,-.355,.589,.687,-.362,-.361,-.338,-.747,.198,.643,.435,-.483,-.107,.823,.196,-.692,-.155,.194,.112,.934,-.776,.581,.543,-.018,.677,.172,-.734,-.386,.385,.452,.511,.677,-.165,.438,.724,.038,.54,-.256,.482,.283,.069,.625,-.079,-.287,.694,.283,-.866,-.118,-.399,-.708,.192,-.62,-.203,-.739,-.691,.12,.108,-.632,-.451,.07,-.624,-.432,-.467,-.662,-.41,-.248,-.564,-.195,.444,.581,.542,-.659,.048,-.778,-.816,-.667,.244,-.514,-.493,.158,.451,.186,-.213,.691,-.297,-.037,.639,-.712,-.015,-.328,-.241,.742,-.638,-.292,.822,.046,-.351,.333,.496,.689,.282,-.457,.535,-.62,.168,.462,-.615,-.677,.158,-.174,.7,.537,.467,.217,.59,.553,-.352,.151,.822,-.651,-.124,.608,.455,-.386,.789,-.341,.061,.896,-.606,-.463,.436,.36,.516,-.691,-.218,-.322,-.732,-.655,.628,.3,-.883,.19,-.377,.659,-.649,-.419,.05,-.622,-.117,.371,-.653,.363,-.49,-.55,-.108,.464,-.51,.581,-.764,-.596,.45,.098,-.598,.358,.21,.664,.216,-.774,.697,.147,-.512,.276,-.72,-.812,.358,-.228,.62,-.212,.083,.645,.262,-.182,.667,-.386,.159,.543,-.569,-.49,.261,.241,-.518,.563,.673,-.077,-.79,.275,-.834,.104,-.544,.343,.312,-.429,-.594,-.798,.177,.144,.65,-.189,-.804,.199,-.716,-.009,.051,-.559,-.539,.185,.135,-.337,.681,.483,-.735,-.125,.501,.581,.154,-.422,-.753,-.149,-.339,.07,.596,-.146,-.883,-.003,-.446,-.594,-.745,.211,-.805,-.612,-.09,.855,.126,.727,.046,-.257,-.668,.167,.174,-.63,-.343,-.568,-.01,-.823,-.622,-.541,-.548,-.525,.07,.221,.648,.315,-.851,-.251,.289,.736,-.792,-.583,.492,-.703,-.281,-.081,.65,.179,-.509,.59,.396,.7,-.554,.129,.72,.345,-.253,.857,-.038,.628,-.255,-.771,-.69,.224,-.212,.692,-.235,.225,.354,.586,.339,.36,.711,-.745,-.675,-.358,-.024,.276,-.771,-.651,-.116,-.892,-.004,-.174,.836,.134,.678,-.077,-.748,-.672,.273,-.425,.146,-.043,.696,-.393,.772,-.009,.207,.509,.49,.645,-.461,.119,.27,-.74,-.75,-.127,.875,-.793,.315,-.621,.442,-.701,.088,-.262,-.719,-.09,.012,-.347,-.802,-.04,.077,-.778,.308,-.667,-.379,-.006,-.274,-.815,-.443,.348,.631,.299,.396,-.637,-.797,-.219,-.826,.113,-.686,.015,.19,-.068,-.91,-.175,.286,.753,-.503,.672,.127,-.784,.363,-.048,.607,.358,.823,-.301,-.103,-.154,.711,-.298,.786,.156,.649,-.443,-.418,-.233,-.815,-.522,-.416,-.715,.144,.054,-.762,.338,.646,.255,-.832,-.649,.068,-.791,-.62,.488,-.144,-.681,.136,-.491,.699,-.16,.217,-.357,.696,-.603,.599,-.505,.217,.087,.841,.161,-.109,.822,-.526,-.291,.501,.457,-.234,-.87,-.098,.732,-.13,-.369,-.563,-.401,-.731,.193,.425,.541,.67,.332,-.165,.558,-.635,.016,-.697,-.207,-.388,-.645,-.424,-.357,.467,.651,-.766,.486,.637,-.763,.714,-.305,-.042,-.217,.71,.328,.113,-.901,-.29,-.323,.809,.027,-.616,-.33,.326,.332,.211,.56,-.66,.251,-.665,.125,-.838,.185,.554,-.399,-.884,-.714,-.108,.063,-.021,-.295,.699,-.245,-.855,-.05,.503,-.102,.516,.684,-.169,.274,-.174,.192,.635,.502,.617,-.792,-.497,-.271,.506,-.226,-.346,.653,-.341,.832,-.224,-.486,.694,-.129,.642,-.295,.32,.343,.481,.424,.327,.072,.605,.643,-.516,-.184,-.33,-.083,.633,.681,-.058,-.744,-.161,.883,-.02,-.168,.055,.664,.737,-.148,-.124,.286,.832,.05,-.552,.608,-.187,-.009,-.725,.389,-.667,.046,-.673,.405,.756,.018,.3,.73,-.806,.428,-.094,.576,-.529,-.616,-.408,.693,-.231,.224,.29,-.75,.262,-.384,-.118,.607,-.689,.134,-.367,-.651,.218,-.765,.116,.327,.601,.269,-.748,-.73,-.655,.066,.254,-.697,.19,-.135,.711,-.201,-.418,-.152,.271,.616,.431,.675,-.753,.389,.767,-.4,-.182,.885,-.298,-.333,.835,-.259,-.651,.375,-.444,.718,.085,-.314,-.629,-.232,-.652,.592,-.53,.19,-.642,.064,.283,.194,-.036,.681,.119,.347,.594,-.612,-.373,.298,.697,.203,-.437,.678,.346,-.399,-.422,-.718,.092,.047,-.891,.037,-.452,-.607,-.694,.71,.051,-.518,-.677,-.289,.158,-.144,.855,-.389,-.023,-.77,-.868,-.668,.255,-.481,-.499,.005,.493,-.18,-.411,.643,.282,-.272,.654,.002,-.862,-.478,.473,.646,-.764,-.586,.545,-.226,.145,.905,-.188,.356,.821,-.151,-.008,.994,-.799,-.659,-.158,-.582,-.063,.707,.38,.342,-.283,.623,.538,.577,.071,-.408,.619,.262,-.161,-.815,.192,-.592,-.556,-.188,-.356,-.803,-.149,-.566,.21,.348,.544,.636,-.32,.226,-.118,.678,-.661,.327,-.257,.191,.149,.645,-.058,-.916,-.102,-.104,-.835,.169,-.631,.014,-.883,.019,.089,.689,.051,-.86,.139,-.636,.309,-.784,-.601,.522,-.175,.473,.645,-.789,.669,.275,-.714,.371,.693,-.847,-.193,.793,.213,-.46,.661,-.474,-.697,.091,-.298,.545,.623,-.149,.359,.147,.565,-.089,.23,.638,-.685,.241,-.077,.154,.796,-.561,-.717,-.098,-.29,-.564,-.345,-.853,.663,-.028,-.849,.366,-.814,-.084,-.455,-.41,.494,-.172,.385,.567,.276,-.842,.069,.541,.474,.203,-.564,.538,-.522,.273,.602,.39,.12,.374,.584,.362,.61,.307,-.213,.832,-.382,-.393,.791,-.324,-.11,-.547,.585,.548,.622,-.387,-.591,-.525,.087,-.67,.268,-.292,-.266,.233,.583,.729,-.24,-.162,-.346,-.099,.627,.028,-.92,-.093,.233,.86,.001,.446,-.695,-.561,.596,.523,-.446,-.289,-.788,.161,.442,-.586,.382,-.653,.174,-.757,-.391,.344,.466,.691,-.019,.225,-.116,.906,-.143,-.144,-.812,-.614,-.355,.748,.156,.11,.915,-.734,-.601,-.277,-.753,.252,.728,.272,.68,.164,-.696,.593,-.481,-.568,-.112,.817,-.506,-.66,.263,-.59,-.654,.363,-.476,.727,.049,-.029,-.51,.659,-.071,-.243,.868,-.132,-.466,.115,.492,-.587,.535,-.031,-.261,.777,.198,-.528,-.605,.11,-.361,.691,-.816,.141,.841,-.874,-.09,.87,-.634,-.307,-.767,-.575,-.324,.221,.558,-.26,-.811,.118,-.215,.759,-.714,.317,.355,.507,-.297,.127,.605,-.597,-.521,-.343,-.653,-.018,-.779,-.246,.742,-.723,.711,.044,-.517,-.111,.449,.557,-.146,-.625,.502,-.685,.157,-.344,-.681,-.26,.176,-.433,-.571,-.865,-.481,-.574,-.692,-.472,-.685,.034,-.719,-.126,-.155,-.022,-.418,.659,-.405,.677,-.782,.557,-.635,-.304,-.054,.805,.245,.623,-.517,-.337,-.277,-.518,.554,-.662,-.393,-.054,.583,.286,.272,.684,.029,-.743,-.676,-.11,-.555,-.166,-.621,.5,-.688,.182,.065,.395,.778,-.049,.089,.504,.53,-.522,-.431,-.877,-.401,-.468,.5,-.66,.043,-.716,-.183,.292,.599,-.166,.237,.624,.406,-.793,-.212,-.637,-.127,-.714,-.484,-.679,.005,-.021,-.907,-.267,.243,-.808,.194,.341,-.827,-.317,.551,-.609,.136,-.117,.159,.658,.521,.618,-.617,.383,-.796,.008,-.701,-.194,.113,.633,.443,-.65,-.081,-.747,.342,-.228,.752,-.815,.529,.663,-.243,-.202,.646,.397,-.462,-.713,-.044,.729,.026,.008,-.69,-.035,.203,-.594,.475,-.681,-.337,.309,.513,-.606,-.52,-.071,.286,.865,-.253,-.079,-.877,.071,-.073,.944,-.753,-.703,-.134,-.408,-.371,.689,-.809,.401,-.791,-.298,-.275,.815,.105,.272,.844,.033,-.442,-.346,.538,.657,-.419,.137,.413,-.478,.503,-.145,-.824,-.554,.592,-.503,-.524,.717,.103,-.211,.369,-.634,-.885,-.589,-.56,-.189,-.643,-.436,-.052,-.317,-.679,-.848,.157,-.709,.395,-.689,.088,-.442,.101,.9,-.087,.335,-.314,.622,.405,-.793,-.178,-.683,-.326,.015,-.623,.211,.256,.485,.367,.369,.603,.033,.38,.537,-.672,-.197,-.203,.835,.119,.676,.253,.058,.038,.198,.656,-.701,-.277,-.29,-.702,-.151,-.411,.628,.458,-.55,-.27,-.642,.424,-.485,-.63,-.539,-.639,-.437,-.369,.674,.29,-.66,-.719,-.09,-.227,.488,-.5,.411,-.153,-.003,.682,.455,.59,.222,.547,-.181,.481,.639,-.12,.364,-.514,-.446,-.878,.365,-.814,-.074,.7,-.275,-.39,.625,-.281,.363,.412,-.376,.556,.423,-.6,-.823,.079,-.777,-.797,.345,.695,-.877,-.233,.274,.585,.045,.757,.322,.496,-.682,-.425,-.051,-.874,.084,-.692,-.018,.188,-.114,.448,.557,.153,-.799,-.668,.527,.652,-.39,.391,.282,.493,.188,-.681,.423,.364,-.817,-.303,-.42,-.549,.416,-.586,.304,.273,-.111,.845,-.873,-.064,-.656,.48,-.654,.364,-.467,-.067,-.755,.332,-.205,-.135,.677,-.69,-.316,-.101,-.078,.112,.675,-.05,.835,.185,.607,.475,-.765,.689,-.129,.263,.53,-.496,.363,.627,-.549,-.091,-.158,-.804,-.635,-.439,-.565,-.858,.565,-.415,-.772,.503,-.305,.51,.248,.559,.439,-.157,.902,-.268,-.589,-.304,-.759,.676,-.044,.278,.571,.551,-.715,.095,-.844,.171,-.645,-.408,.121,.535,-.347,.459,-.669,-.332,-.378,.341,.718,-.751,.519,-.118,.503,-.487,.708,-.292,-.706,-.23,.034,.633,.464,-.159,.01,.993,-.76,-.409,.516,.357,.552,.061,.428,-.609,.466,-.52,.318,.589,.37,-.457,-.444,.468,.618,.021,.362,-.609,.12,.324,-.02,.896,.01,-.138,.847,-.765,.701,-.344,.015,-.114,-.74,.347,.297,.229,.572,.65,.326,-.757,.607,.401,-.864,.681,-.066,.269,-.103,-.866,-.425,.415,-.785,-.145,-.655,-.024,-.758,-.19,.835,-.39,-.291,-.165,.652,.115,.423,.565,-.639,.422,-.234,-.565,-.504,-.557,.052,.862,-.444,.694,.095,-.632,.653,.404,-.544,.068,-.114,.715,-.344,.702,.237,-.442,.167,.494,.018,-.839,.187,-.645,.305,.148,-.58,-.383,.353,-.599,.362,-.852,-.438,.715,-.421,.728,.038,-.162,-.019,-.726,.386,.248,-.798,-.611,.611,-.248,-.852,-.102,-.784,.275,.01,-.611,.528,-.088,-.804,-.69,.655,.254,.153,-.125,-.805,.232,-.283,.726,-.549,.603,.525,-.163,.167,-.811,-.614,.298,-.55,.519,.571,.562,-.633,.675,.153,-.764,.74,-.123,-.192,-.693,-.148,-.462,.678,.343,-.393,-.387,.689,-.751,.531,.576,-.809,.492,.669,-.44,-.413,-.597,-.854,-.067,-.767,.313,.664,-.464,-.223,-.66,.048,-.72,.401,-.795,-.106,.486,-.603,-.643,.146,.905,-.273,-.559,-.556,-.444,.558,-.598,.142,.698,-.347,.03,-.507,.566,-.815,-.304,-.687,-.849,-.254,-.855,-.069,-.472,.682,.054,-.137,.559,.483,.248,-.711,.36,-.38,-.744,.146,.054,.923,-.653,-.627,-.119,.363,.525,-.524,-.695,.389,-.746,.153,-.64,.073,.284,-.623,.327,.194,-.648,.394,-.218,-.384,-.25,.599,-.05,.957,-.713,.031,-.039,.712,.547,-.434,-.82,.076,.457,.558,-.678,.073,-.556,-.327,-.709,-.705,.482,-.573,.349,-.466,.635,-.612,-.366,-.793,-.191,-.253,-.131,.664,.126,.902,-.146,-.345,-.804,-.048,.44,-.281,.562,-.66,-.261,.261,.6,.477,-.791,.105,.864,-.626,-.679,.287,-.146,-.659,-.418,-.263,.424,-.779,-.137,.036,-.57,.561,.513,-.397,.463,.737,-.039,-.255,.094,.693,.387,-.177,-.834,-.486,.744,-.044,-.087,.577,-.619,-.039,-.186,.549,.474,.688,.255,-.575,.712,-.012,-.557,-.046,-.835,.189,.203,.798,-.448,.491,-.038,.515,-.652,-.429,-.131,-.718,.034,-.052,.188,.711,.325,-.689,-.194,-.446,-.366,.613,.312,.43,.065,.536,-.163,.539,.487,.059,-.903,-.286,-.218,-.415,.633,-.345,-.788,.038,.319,.793,.095,.221,.772,-.704,-.614,-.504,-.306,.144,.906,-.26,.523,.644,-.06,.385,.632,.261,.01,-.422,.659,-.629,.346,.156,.08,.526,.519,-.324,-.76,.186,.708,.141,-.18,.559,.577,-.574,.095,-.813,-.645,.34,-.286,.624,.668,-.419,.067,.277,.739,-.797,-.14,.567,.477,.517,-.52,-.725,-.594,-.389,-.647,-.674,-.185,.253,.452,-.31,.549,-.155,-.74,.336,.553,-.477,-.699,-.679,.277,-.069,-.594,-.113,.408,-.159,-.889,-.189,-.102,.726,.358,.724,-.117,-.422,-.242,.698,.326,-.611,-.494,-.351,.097,.95,-.797,.246,.117,.633,-.597,.524,-.207,-.619,.309,.215,.647,-.418,.19,-.687,-.021,-.543,-.679,.196,-.32,.532,-.602,.216,.396,-.379,.565,-.369,.78,.032,.712,.097,.058,-.201,.737,.301,-.008,.27,.633,.716,.105,-.144,.083,.908,-.164,-.358,.737,-.475,.559,.113,.4,-.205,-.222,.677,-.717,.076,-.099,-.691,.202,-.027,-.571,-.304,-.874,-.332,.824,-.094,.709,-.133,-.51,.026,-.567,.564,-.665,-.245,.257,-.33,-.756,.188,.595,-.598,-.085,.715,-.276,-.215,.105,-.917,-.203,-.215,-.729,.328,-.479,-.505,-.875,.26,-.098,.665,-.647,.383,-.492,.54,.008,.457,-.493,.701,-.25,.391,.686,-.833,-.454,.635,-.791,-.445,.165,.492,-.646,.175,.231,.227,.776,-.491,-.639,.048,-.847,.007,-.653,.486,.544,-.469,-.737,-.656,-.259,-.519,-.253,-.39,.633,.358,.623,.299,-.616,.471,-.353,-.474,-.593,.299,-.596,.532,-.168,.483,-.734,-.113,-.377,.395,.455,.285,.847,-.03,-.366,-.796,-.108,-.403,-.741,-.441,-.144,-.822,.183,.251,-.711,.358,.238,.542,.457,-.523,.614,.051,-.416,.677,-.514,.101,.007,.697,-.462,.712,-.014,-.161,.812,-.432,.08,.847,-.453,.384,.698,-.794,.003,-.596,.542,-.282,.854,-.137,-.476,-.629,-.576,.685,.268,-.621,.474,-.696,-.464,-.327,-.775,-.505,-.115,.908,-.166,-.083,.326,.603,-.709,-.198,.037,.113,-.444,.642,.669,-.331,-.529,.696,.149,-.524,-.723,-.072,-.032,-.661,.146,.21,-.607,.455,-.644,.407,-.629,-.793,.047,-.676,.455,-.315,.835,-.106,.641,.449,-.091,.415,-.787,-.069,-.051,.375,.591,.733,-.08,.041,-.046,-.411,.66,.638,.252,-.881,.718,-.23,-.29,.185,-.723,.371,-.086,-.905,-.203,-.405,.759,.023,-.167,.668,.392,-.542,.14,.407,.614,.076,.35,-.031,.354,.6,.724,.061,-.186,.346,.22,.55,.725,-.108,.061,-.336,-.324,.615,.115,.873,.058,-.302,-.823,-.01,.505,.693,-.225,-.349,-.805,-.077,.133,-.909,-.1,.552,-.654,-.207,-.631,.28,-.817,-.124,-.592,.541,-.231,.652,.375,-.656,.269,-.687,-.07,-.898,.015,.645,-.187,.352,.208,-.693,.402,.407,.199,.516,.486,-.637,.244,.628,-.536,-.231,-.637,.002,.321,-.639,.2,.232,-.306,-.547,.51,-.659,.041,-.727,.443,-.565,-.869,.45,.64,.167,-.108,-.867,-.415,-.354,.809,-.101,.676,.04,-.792,.025,-.678,.457,-.648,.118,-.797,-.601,-.157,.403,-.621,.45,.012,.689,-.036,.235,.069,-.789,.29,.361,.714,-.559,.247,-.567,.523,.55,-.573,-.511,-.614,.228,.262,-.253,-.319,.653,.201,-.886,-.289,-.262,-.855,-.086,-.622,.278,.228,.584,-.093,.433,-.599,.425,.132,-.389,.35,.465,.653,-.416,.167,.221,.773,-.831,.368,.74,-.467,-.339,-.72,-.654,.314,-.687,-.848,-.19,-.813,.177,.637,-.448,-.46,-.347,.704,-.678,-.454,.717,.002,.41,.766,-.385,-.674,-.299,-.407,-.671,-.284,.199,-.607,-.199,.388,.377,-.39,.57,-.673,-.312,-.389,-.54,.62,-.111,.375,-.762,-.51,.25,.5,.477,.733,-.213,-.173,.378,-.698,-.693,-.2,-.76,.285,.272,-.495,.568,.651,.417,-.322,.661,.371,-.282,-.146,-.067,.692,.129,-.541,.579,-.142,-.852,.106,-.48,.099,.485,.642,.415,.028,.601,-.558,-.334,-.594,.49,-.552,-.5,-.585,-.594,-.672,-.161,.265,-.341,.776,.126,.041,.915,-.238,.232,.635,.381,.56,-.56,-.504,-.366,.496,.407,-.213,.876,-.071,.295,.686,.286,-.157,.901,-.155,.022,.781,.293,-.226,.761,-.484,-.471,-.538,-.83,.711,-.301,-.187,-.561,-.457,-.669,.472,.303,.418,.737,-.131,-.056,-.382,.8,-.19,.593,-.375,-.732,-.567,.47,-.827,-.376,-.715,-.599,-.085,.857,-.886,.593,-.253,.424,.471,-.67,.203,.041,-.882,-.411,-.656,.311,.067,-.575,.502,-.72,-.54,-.639,-.183,.685,.269,-.174,.724,.065,0,.66,-.008,-.856,-.605,-.19,-.877,-.678,.289,-.153,.39,-.776,.08,-.223,.01,.656,.58,-.351,-.838,.412,-.661,-.703,-.267,-.855,-.152,.24,-.331,.657,.63,-.34,-.687,.562,-.515,.292,.33,.41,.473,.707,-.009,-.607,.712,-.24,-.362,.672,-.214,-.604,-.708,-.222,-.011,-.508,.388,.334,.436,.672,-.748,.118,-.878,-.398,-.506,.629,-.453,.538,-.67,-.059,.028,-.891,.038,.623,-.515,-.351,-.316,-.621,.419,.173,.828,-.757,-.519,-.385,.441,-.322,-.118,.636,-.466,-.665,.14,.4,-.136,.599,-.636,.251,-.814,.183,-.064,.688,.238,.784,.191,.446,.728,-.399,-.376,.773,.05,-.655,.368,-.399,.19,-.346,.667,-.668,.114,-.636,.632,.446,-.005,-.717,-.202,-.215,-.039,-.523,.605,-.69,-.275,.082,.211,.77,-.648,-.004,-.918,-.067,-.011,-.729,.384,-.697,-.234,.108,.086,.913,-.68,-.723,-.081,-.087,-.545,.554,-.692,.705,-.038,-.607,.493,-.673,.148,.34,-.257,.626,.257,-.084,.665,.695,.216,-.115,-.65,-.402,.096,.18,.859,.065,-.659,-.281,-.496,-.202,-.432,.631,.291,-.69,.364,-.655,-.341,-.45,.237,.76,-.75,.236,-.833,-.487,-.717,-.062,-.29,-.047,-.91,-.219,.519,.306,.363,-.193,-.767,.276,.387,-.799,-.03,-.61,.293,-.871,.567,-.557,.222,.343,-.709,.298,-.494,-.231,.514,.221,-.864,.054,-.715,.068,-.064,-.038,-.88,.072,-.71,-.219,-.052,-.688,.223,-.033,-.126,.476,.541,-.195,-.16,.68,.576,-.459,-.659,-.257,.844,.004,.061,-.698,.423,-.505,-.661,-.324,-.534,-.647,-.127,.655,.328,-.735,-.145,.811,-.86,.671,.13,-.796,.37,-.714,-.663,.427,-.709,.186,-.623,.385,-.733,.705,-.15,.169,-.563,.589,-.161,.114,-.576,.552,.684,-.044,-.738,.094,-.747,.353,.048,.907,-.336,.245,-.554,.534,-.262,-.812,.109,-.704,.006,-.378,.179,-.789,.268,.602,-.581,-.017,.301,-.851,-.283,.7,.18,-.18,-.564,.584,-.13,-.414,-.716,.145,.576,-.613,-.298,-.717,-.153,-.126,-.361,.135,.567,-.691,-.074,-.468,-.429,.666,-.733,.495,.309,.39,-.354,.822,-.182,-.3,.532,.43,.645,.436,-.295,-.106,.801,.242,.112,.886,.017,.445,.001,.542,-.649,-.183,-.595,.2,.892,-.174,-.058,.976,-.81,.535,-.634,.127,.607,-.319,.372,-.625,.455,-.319,.335,-.693,.332,-.677,-.157,.253,.189,.198,.628,.172,-.777,-.735,.726,-.218,-.241,.287,.865,-.249,-.669,.004,-.655,.559,.317,.295,-.077,.913,-.215,.695,-.288,.15,.569,-.441,-.702,.624,.483,-.254,-.488,-.697,-.166,.684,.312,-.486,-.699,-.279,-.072,-.002,-.057,.716,.534,-.576,-.557,.533,.065,.446,.201,.308,.584,-.522,-.592,-.491,.678,-.437,-.109,-.012,-.758,.34,.672,.353,-.359,-.544,-.425,.377,-.031,-.916,-.162,-.624,-.283,-.658,-.558,.094,.402,-.506,.581,-.778,-.074,-.487,.627,.398,-.796,-.288,-.717,-.156,-.056,.224,.773,-.716,.677,-.378,.105,.309,.708,-.886,.17,.845,.114,-.48,-.679,.022,.639,-.474,.117,.496,.691,-.107,-.324,-.546,.499,.417,-.135,.589,-.484,-.232,.524,.384,-.603,.415,-.646,-.06,.322,-.417,-.738,.017,-.487,-.454,.428,-.59,.541,-.112,-.175,-.808,-.605,-.548,.425,.244,.625,-.07,.377,-.48,.701,-.136,.075,-.904,-.031,-.457,.301,.431,.206,.177,.632,-.691,.24,-.141,-.654,.308,-.607,.724,.061,-.038,.377,-.811,-.153,.64,-.168,-.834,.477,-.535,-.837,-.667,.033,-.678,-.258,.599,.403,.06,-.721,.394,-.684,.244,-.207,.002,.38,.593,.677,-.172,-.642,.463,.66,-.65,.727,.041,-.005,.695,.221,-.042,.493,-.71,-.012,.649,.215,.203,.654,.404,-.524,-.06,-.247,.705,-.642,-.452,-.303,.613,.489,-.498,.597,-.527,-.439,.577,.269,.298,.714,.108,-.262,-.107,-.682,.435,-.674,.049,.206,-.67,.196,-.549,.363,.492,.402,-.109,-.656,.47,-.49,.473,.301,-.417,.775,-.325,.693,.166,.081,.383,.692,-.825,-.521,-.62,.084,.231,.864,-.34,.539,-.277,.48,-.38,.065,.574,.703,-.129,-.555,-.55,-.609,-.297,.545,-.639,-.377,.331,-.507,.533,.661,-.274,-.631,.186,-.209,.691,-.383,.689,-.539,.24,.788,-.449,-.326,-.806,.008,.716,.005,-.498,-.406,-.168,.591,-.459,.642,-.627,.066,-.833,-.565,-.321,.817,-.019,-.333,-.7,-.717,-.429,.754,-.088,-.623,.352,-.78,.491,-.649,.214,.109,.577,.479,.444,-.681,-.596,.346,.249,.537,.567,-.449,-.698,-.664,-.27,-.48,.642,-.399,-.546,-.425,-.214,.575,-.186,.872,-.338,.347,.686,.239,.706,-.325,-.198,.619,.497,-.127,.645,.43,-.148,.645,.386,.054,.625,-.254,.376,.496,-.706,-.282,.226,-.373,.65,-.512,-.654,-.311,.47,-.564,.373,-.305,-.663,.376,.499,.669,-.027,.091,.702,.378,-.655,.379,-.108,.223,.558,.455,-.406,.705,.153,-.614,.285,-.865,-.489,.097,.479,.094,-.826,-.584,.584,-.605,-.256,-.305,.737,-.499,.734,-.023,-.216,-.67,.262,-.446,-.326,-.802,-.342,.158,-.794,.267,-.661,.169,-.715,.379,-.812,-.222,-.504,-.594,-.557,.599,-.289,-.85,.715,-.268,.021,-.593,.497,.049,-.679,.1,-.526,-.677,-.012,-.604,-.483,.596,.171,-.634,.298,.197,-.464,.263,.44,.538,.648,-.262,.293,-.723,-.77,-.644,.409,-.183,.52,.606,.066,.25,-.881,-.217,.434,-.716,.159,.477,-.737,-.167,-.668,-.375,.008,-.557,-.455,-.685,.563,.514,-.83,.281,-.845,.042,.172,-.688,.419,.526,.55,.145,.305,.829,.022,-.635,-.312,.299,.047,-.601,.532,-.694,.12,.095,.676,.193,-.709,-.123,.882,-.812,.188,.807,.186,.722,-.167,.03,.537,.146,.415,.636,-.405,-.561,.441,-.627,-.701,-.7,-.057,-.421,.714,.115,-.229,-.367,-.793,-.191,-.608,.497,-.027,-.289,-.843,-.131,.454,-.692,-.545,.681,.071,.216,-.675,.199,.127,-.42,.166,.513,-.517,.665,-.352,.715,-.14,.093,-.628,-.19,-.698,.136,-.818,-.601,.564,-.623,-.337,-.02,-.192,.715,-.404,-.763,-.055,.125,.916,-.81,-.375,.686,-.599,.649,-.338,-.608,-.012,-.889,-.379,.672,.27,.059,.025,-.821,-.634,-.319,-.103,.638,.629,.001,.351,.153,-.473,.621,.053,-.913,-.235,.457,-.757,-.114,.243,.752,-.802,-.673,.231,-.399,-.143,.78,.26,.211,.121,.651,.713,.117,-.352,-.039,-.885,-.395,.248,-.809,-.562,-.381,-.745,.136,-.644,.042,-.827,-.286,.382,.517,-.197,.19,.627,.606,.501,-.034,-.717,.017,-.126,-.348,-.42,.579,-.622,-.14,-.855,.557,-.58,.197,-.711,-.15,.058,-.574,.568,-.224,.491,-.403,.485,.066,.94,-.858,.258,.665,.336,.59,-.304,-.866,.107,-.803,.262,-.25,.843,.023,-.518,.612,.075,.706,.136,-.396,-.353,.693,-.636,-.575,.435,.182,-.428,.211,.49,-.251,.805,.153,.566,-.044,.441,.588,-.613,-.124,.517,.67,-.195,.551,.586,.006,-.691,.116,-.343,-.159,.59,.456,-.195,-.82,-.536,-.643,.01,.303,.731,.029,-.078,.685,.27,-.044,.595,-.552,.132,-.654,.371,-.309,-.21,-.871,-.054,-.7,.169,-.122,.042,.363,.599,-.6,-.226,.393,-.717,-.019,-.283,-.415,.769,-.349,.359,-.825,-.215,.23,-.767,.28,-.601,.506,-.012,.412,-.724,-.563,.729,-.023,-.35,-.235,.766,-.47,-.535,.572,-.653,.514,.623,-.661,.041,.844,.16,-.681,-.045,.237,-.522,.465,.257,.406,-.509,.489,-.518,-.629,.066,.604,.527,-.313,-.243,.019,.649,-.687,-.268,.122,-.043,.865,-.44,-.573,.337,.267,.023,.961,-.677,-.356,.806,-.075,.487,-.545,-.756,.169,.84,-.822,.117,-.261,.701,-.712,-.212,-.298,-.625,.461,-.029,.081,.436,.567,-.562,.598,-.275,.116,-.498,.61,.036,-.801,-.715,.303,-.687,-.881,.449,.752,-.317,.584,-.592,-.318,.355,.713,-.736,.605,.398,-.879,.015,-.605,.532,.492,-.399,.487,-.306,-.761,-.602,-.476,.625,-.597,.622,-.2,.388,.428,-.576,.406,.371,-.813,-.12,.106,-.193,.709,.484,-.719,-.008,-.681,.26,.005,.671,.1,-.798,.571,-.192,.456,.606,-.392,-.675,-.008,-.897,.018,.037,-.878,.083,-.717,-.034,-.219,-.708,.054,.022,.676,.301,-.036,.281,.584,.401,-.634,.223,-.838,-.409,.671,-.625,-.459,.736,-.26,.032,-.905,-.022,-.226,-.819,-.508,-.069,-.883,.058,-.479,.108,.484,-.676,.142,-.538,.466,.713,-.392,-.586,.337,.248,-.264,.52,.459,.341,-.824,-.035,-.433,.714,-.43,.658,.387,-.116,.638,-.229,.354,.511,-.506,.381,.429,.774,-.295,-.672,-.264,.224,-.446,.652,-.751,.707,.141,-.38,-.559,-.611,-.155,.735,-.169,-.228,-.536,-.065,.475,.712,.001,-.548,-.719,-.077,.018,-.643,-.42,.095,-.637,.376,-.64,-.692,.076,-.411,.551,-.025,.453,.618,.11,.328,.27,-.774,-.653,-.078,.944,-.767,.378,.589,.312,-.649,-.424,-.326,-.717,-.009,-.166,-.487,.153,.459,-.412,-.595,-.876,.677,-.357,-.438,.209,.431,.532,.08,.425,.571,.46,.734,-.127,.74,-.067,-.116,.642,.442,-.3,-.408,-.645,.311,.237,.863,-.043,.181,-.863,-.431,.711,.039,.117,.67,.316,-.643,-.068,.21,.647,-.663,.312,-.264,-.194,-.874,-.259,-.256,-.838,-.354,-.213,-.837,-.439,.439,.498,.33,-.078,-.901,-.266,-.094,.758,.311,-.707,.054,.03,.186,.788,-.644,.697,.221,-.337,-.356,.18,.555,-.287,-.779,-.574,-.508,.506,.235,.653,.413,-.455,.691,.165,.109,-.453,.742,-.297,.484,-.452,.455,.351,-.694,-.752,.443,-.722,.121,-.512,.551,.175,-.567,-.343,-.833,-.106,-.847,.141,-.008,.962,-.862,.679,.197,-.678,.474,.601,-.88,.601,.483,-.782,-.708,.092,-.179,.216,.819,.145,-.632,.433,-.419,-.349,-.764,-.497,.666,-.431,.043,.419,-.605,-.822,.608,.506,-.059,.391,.789,-.342,-.577,.533,-.436,-.701,.056,.106,.537,.626,-.421,-0,.873,.091,-.29,-.759,-.645,-.534,.635,-.368,-.717,-.166,-.16,.097,-.768,-.833,.436,.766,-.214,-.302,-.718,-.727,-.636,-.052,-.863,.47,-.672,.202,-.113,.358,.588,.404,.686,-.792,-.209,-.092,.674,.74,-.08,-.208,-.4,-.611,-.857,.49,.651,-.513,.122,.827,-.449,-.464,.35,.406,-.08,.486,.542,.154,.695,.358,.119,.894,-.329,-.703,.056,.081,.676,.152,-.759,.349,-.048,.615,.733,.012,-.066,.211,.784,-.726,-.172,-.874,-.311,.345,.035,.602,-.239,.868,-.097,.523,-.687,-.054,.205,.777,-.663,-.095,-.183,.71,-.454,-.583,-.752,-.044,-.825,-.613,.327,.244,.551,.716,-.283,-.143,-.145,-.707,.388,-.634,.167,.258,.103,-.877,-.415,.182,-.014,.681,-.065,-.893,-.323,.544,.589,-.702,.651,.196,.213,.654,-.213,.334,.625,-.484,-.423,.146,.377,.577,.066,-.775,.315,-.38,.147,.55,-.077,.869,.09,.03,-.806,-.7,.684,-.231,-.54,-.698,-.193,.162,-.17,-.863,-.377,.531,-.214,.495,-.388,.762,-.398,.442,.673,-.711,-.57,.547,.03,-.583,-.566,-.286,-.351,.702,-.678,.483,-.003,.512,-.594,.484,-.631,.486,.387,.357,.281,-.786,-.599,-.679,-.249,-.436,-.367,-.685,-.691,.38,-.777,-.425,-.205,-.867,-.019,.398,-.797,-.099,-.438,-.583,-.807,-.259,.874,-.199,-.644,.274,-.767,.601,-.303,.389,-.55,-.387,-.858,.013,.881,-.432,-.25,-.76,-.694,-.069,-.78,-.798,-.672,-.344,.087,.562,.32,.287,-.086,-.846,-.514,-.184,.772,-.865,.457,.693,.062,.3,-.838,-.364,-.131,.151,.658,.023,.9,-.37,-.68,.196,-.371,.398,.701,-.546,.696,.197,-.175,.702,.186,-.28,.412,-.649,-.73,.691,-.25,-.473,.276,.528,.444,-.206,.764,-.73,.159,-.823,.22,.028,.406,.583,.522,-.696,-.127,.605,-.58,-.059,-.176,-.884,-.066,-.28,-.412,.612,-.354,-.779,-.409,-.683,.165,-.315,-.04,.852,.149,.224,.761,-.557,.617,.367,.141,.326,.758,.158,-.077,-.791,.265,.698,-.37,-.053,-.14,.894,-.324,.38,-.772,.106,.684,-.218,-.559,-.395,-.171,.599,-.358,.698,-.569,-.461,-.638,.241,.322,.18,.577,-.571,-.296,-.887,.207,-.298,.674,-.415,-.604,-.81,.696,.213,-.439,-.045,-.783,-.803,-.723,-.098,-.119,.073,-.308,.695,-.697,.178,-.068,.722,-.213,-.337,-.479,.687,.006,-.708,-.178,-.342,.116,-.817,-.61,.447,-.638,-.669,.74,-.021,-.023,.73,.022,-.16,-.576,-.243,.422,.691,.264,-.369,-.218,.885,-.171,.18,.877,-.028,.566,-.402,-.798,.031,.777,.299,-.417,-.602,.361,-.651,-.395,.105,.156,.244,.619,.123,-.718,.389,-.531,-.287,.468,.684,.181,.13,.314,-.652,.404,.529,.595,-.767,-.348,.697,-.818,-.319,.141,.589,.144,.884,-0,.022,.893,.015,.25,.636,.369,.639,.448,-.064,.687,.303,-.404,-.524,-.18,.488,.297,.131,.603,.617,-.494,.171,.347,.345,.492,-.612,.498,-.097,-.612,.489,-.239,.624,-.23,-.808,-.677,.285,-.1,-.122,-.189,.702,.73,-.157,-.266,.706,-.336,-.092,.023,-.08,.718,.627,-0,.355,-.678,-.002,-.599,.593,.015,.4,.548,.132,.407,-.161,.789,-.618,.681,-.408,-.245,-.433,.687,.131,-.542,-.412,.39,-.67,.232,-.446,-.281,-.759,.236,.738,-.052,-.256,.298,.288,.548,.458,.736,-.118,-.189,.027,.663,-.148,.869,.051,.62,.484,-.058,.363,.793,-.008,-.34,-.767,-.505,-.142,.788,-.512,.705,-.256,.137,.234,.757,-.838,.171,.843,-.804,-.353,.146,.568,.015,.35,.606,-.455,-.012,.536,.359,.71,-.68,-.13,.869,-.811,-.053,.895,-.353,.539,.119,.423,.571,.587,-.208,.189,.901,-.242,.314,.723,-.641,-.56,.51,.117,.563,-.41,.378,-.209,.333,.573,-.059,-.156,.718,.706,-.087,.188,.625,.268,.208,-.204,.146,.633,-.692,.223,-.127,.51,-.673,.093,.638,.426,.015,-.416,.43,.408,.188,.055,.669,-.091,.458,.557,.687,.279,-.342,-.521,-.065,.489,.667,.339,-.653,-.684,.146,-.453,-.652,-.238,.287,.512,.214,.415,.577,.552,-.593,-.123,.813,-.561,-.066,-.876,-.422,-.07,.864,-.566,-.053,-.836,.187,-.405,-.735,.072,-.51,.551,.178,.513,-.7,-.177,-.427,-.65,.274,.388,-.717,.225,.618,-.561,-.057,.422,.707,-.484,.241,.005,.658,.714,.098,-.365,.412,.783,-.318,.412,.429,.402,-.465,-.656,-.546,-.163,.772,-.515,-.02,-.917,-.056,.428,.689,-.529,-.027,-.862,-.479,-.172,.797,-.779,-.659,.084,-.724,.548,-.508,.321,.696,-.141,-.584,-.471,.623,-.773,.656,-.318,-.61,.168,.83,-.847,-.399,-.756,.005,.591,-.582,-.308,-.283,.752,.219,.052,.537,.519,.535,-.014,.467,.608,-.488,-.488,-.184,.898,-.233,-.69,.089,-.43,-.084,.901,-.071,-.234,-.683,.387,-.633,.439,-.259,-.232,.708,.32,.469,-.693,.147,-.394,.335,.468,-.419,-.662,.263,.571,.483,.131,-.704,-.043,.127,.253,.001,.653,.727,-.176,-.305,-.687,-.193,.214,-.592,-.438,-.585,.527,.65,-.393,-.073,.256,.63,-.004,-.181,.716,.671,-.442,-.251,-.054,.577,.494,-.117,.789,.257,-.534,-.475,-.734,.268,-.671,.404,-.211,-.699,.375,-.719,-.019,-.155,-.045,-.826,-.598,-.559,-.597,-.298,-.043,-.602,.542,-.701,.03,-.354,-.157,-.761,-.801,-.406,-.19,.591,-.665,.095,.223,-.57,.529,-.512,-.065,-.91,-.183,.421,.692,-.533,-.664,.157,.193,-.67,-.201,-.514,-.538,.548,.122,.54,-.186,.488,-.517,.565,-.787,-.686,-.085,-.488,.156,-.271,.694,-.563,-.553,.129,-.07,-.781,-.794,-.466,-.654,.17,.225,-.766,.284,-.106,.911,-.818,.72,.07,-.074,.449,-.596,-.744,.662,.185,.195,-.028,-.879,.076,-.636,-.471,-.175,-.657,.097,-.74,.615,.399,-.833,-.134,.905,-.166,-.396,-.713,-.569,-.208,.876,-.302,-.615,-.475,-.431,.257,-.279,.662,.204,-.447,.627,-.659,-.42,-.193,-.682,.258,-.005,-.071,.968,-.798,-.643,-.078,.331,.519,.063,.46,-.067,.806,.24,-.38,-.756,.067,-.717,-.218,-.142,-.141,.906,-.228,.716,-.245,-.284,-.33,-.143,.632,-.185,.601,.438,-.68,.248,.038,-.123,.863,-.391,.156,-.762,-.805,-.313,-.828,-.093,.112,-.893,-.324,-.698,-.199,.153,-.538,-.426,-.824,-.661,-.027,-.694,.652,.397,-.595,.629,.458,-.024,-.463,.623,.171,.094,.85,.133,-.303,.482,.461,-.046,-.89,-.351,.605,-.306,-.793,.671,-.436,-.018,.111,.787,.264,-.687,.231,-.046,.681,-.422,-.12,.058,-.82,.228,.74,-.027,-.118,-.537,.586,-.451,.279,-.129,.659,.15,.903,-.281,-.694,.069,.127,.286,-.855,-.032,.388,.345,.465,.074,.584,.48,-.653,.117,-.762,.6,.513,-.556,-.62,.017,.344,.19,.486,.509,.193,.217,.619,.584,.154,.35,.253,.766,.21,-.572,.53,.044,.322,-.517,.532,.582,.466,.121,.568,-.369,.4,-.721,-.033,.014,.18,.236,.614,-.254,.179,.606,-.687,.081,.149,.696,.22,-.082,-.491,.618,-.671,-.463,-.04,.535,.418,-.693,-.628,-.127,-.902,-.089,.705,-.313,.051,.083,.316,.613,.402,.78,-.097,-.129,-.803,.235,.603,-.532,.146,-.208,.885,-.271,.638,-.336,-.656,.721,-.267,-.159,.528,-.658,.072,-.685,.214,.052,.663,-.095,.315,-.564,.046,.413,-.69,.222,-.214,.367,-.726,.232,.116,.844,-.605,.707,.012,.152,.278,.121,.615,-.157,-.862,.066,.144,-.3,.69,-.005,.423,.578,.679,.247,-.666,.221,-.652,.454,.068,.639,.439,.037,-.576,.555,-.045,-.904,-.003,-.654,-.27,.27,.67,-.18,-.677,-.145,-.878,-.326,-.666,.321,-.029,.058,-.505,.612,-.5,.258,.409,.613,.485,-.577,-.621,-.471,-.399,-.18,.827,.153,-.675,-.191,-.505,-.372,.335,.482,-.393,-.777,-.123,.583,-.36,.382,.032,-.658,.478,.632,-.345,.312,.613,.374,-.877,.384,-.713,.238,-.35,-.804,-.075,.495,-.547,.357,-.497,-.321,.494,.07,-.767,-.861,.658,-.483,-.203,.676,-.157,.295,.356,-.712,.279,-.725,-.062,-.088,.68,-.062,-.748,-.685,-.034,.217,-.345,-.218,.623,.522,.635,-.447,.412,.781,-.175,.354,.742,.15,.652,.122,-.886,-.31,.819,-.354,-.483,.702,-.193,.679,.117,.196,-.588,-.53,.09,-.668,.314,-.188,-.415,-.252,.578,-.485,.625,-.511,-.707,-.276,-.147,-.569,.581,-.302,.09,.852,-.557,.652,.297,.123,.15,-.721,.378,.734,-.192,-.215,-.158,.902,-.174,.251,-.471,.593,.355,.216,.546,.052,-.214,.711,-.481,-.261,.524,.499,.498,.252,.678,.271,.029,.425,-.175,.581,.164,.653,.397,.633,-.506,.066,-.687,-.136,-.49,.063,.541,.514,.452,.01,.533,.53,.593,.063,-.407,-.626,.347,.707,.07,-.507,.346,.699,-.864,-.549,-.611,-.026,-.65,-.025,-.801,-.567,-.464,-.638,-.63,.427,.007,-.353,.814,-.293,-.324,.705,-.626,-.36,-.8,-.141,.626,.46,-.6,.55,-.345,.44,-.361,-.799,-.147,-.686,-.223,.203,.543,-.435,-.838,.704,-.165,-.502,.598,.513,-.513,-.292,-.609,.454,-.082,-.876,-.406,.008,.908,-.112,.577,-.599,-.34,-.676,-.031,.243,-.593,-.23,-.876,.477,-.597,-.677,-.659,-.403,-.076,-.379,.36,.468,.499,.636,.066,-.204,.761,-.85,.412,-.738,-.505,.555,-.583,-.476,.139,.843,-.412,.081,.85,.135,.711,-.291,-.215,-.287,.44,.495,.497,.703,-.214,-.391,.54,.356,-.043,.961,-.714,-.567,-.478,-.61,.248,-.877,-.268,-.714,-.053,-.342,.006,-.919,-.079,-.194,.881,-.074,-.584,-.39,.338,-.473,.625,-.747,-.649,-.412,.076,-.583,.502,-.634,-.574,-.187,.434,-.212,-.522,.576,-.316,-.536,.513,-.494,-.608,-.561,-.679,-.354,-.275,-.422,-.402,.531,-.704,.066,.061,-.28,-.724,.298,-.408,.68,.186,-.474,.657,.1,-.592,.02,.384,.047,.571,.494,-.063,.871,-.412,.619,-.488,-.44,.552,.028,.439,-.637,-.179,-.654,-.24,-.791,-.602,-.514,-.53,-.702,.722,.074,-.246,-.428,.116,.524,.685,.248,.017,-.645,-.238,-.587,.058,.577,.488,-.659,-.42,-.207,-.448,.653,-.697,.546,-.463,-.741,.67,-.417,.061,.083,-.317,.692,.06,-.154,.715,.269,-.716,-.841,.293,.835,.027,.736,-.184,-.171,-.491,.589,.166,-.084,-.794,-.738,-.299,-.382,.618,.598,.141,.337,-.673,.097,-.586,-.352,-.711,.261,.04,.922,-.624,-.646,-.432,-.333,-.062,-.886,.052,.128,.912,-.79,-.701,-.29,-.117,-.665,-.108,-.608,-.693,-.319,-.244,.148,.114,.665,.561,-.602,.12,-.621,-.028,.358,-.081,-.356,.677,.373,.807,-.323,.568,-.635,-.083,.702,.173,-.38,.547,-.655,-.027,-.338,.058,.6,.256,.739,-.859,.687,.217,-.542,.201,-.811,.226,-.284,-.788,-.542,.106,-.757,-.885,.415,.789,-.254,.223,-.737,.331,.171,.092,.667,-.463,.73,-.238,.7,.183,-.42,.63,.368,-.801,.504,.698,-.319,-.36,.075,.585,.304,.447,.474,.141,-.83,.204,-.363,.498,.409,.695,.119,.133,.702,-.339,-.295,.626,-.538,-.01,.297,-.828,-.399,-.273,-.839,-.265,-.125,-.787,.265,.49,.644,-.581,-.683,.175,-.379,-.413,-.661,.273,.369,.689,-.863,.539,.127,.42,.166,-.379,.664,-.078,-.834,-.553,-.526,-.635,-.322,.399,-.688,-.679,.55,-.466,-.725,.051,-.878,.08,.55,.589,-.605,.515,.65,-.034,.724,-.107,-.435,.296,.559,.409,-.51,-.453,.399,-.227,.743,-.871,.36,.71,-.783,-.282,.572,.412,.626,.126,.308,.056,.897,-.022,-.459,-.721,-.148,.683,.281,-.259,-.192,.776,-.713,.712,-.012,-.563,.059,-.552,.575,-.376,-.685,.278,.28,.533,.438,.668,.328,-.265,.26,.805,.138,.688,.257,-.312,-.061,-.352,.68,-.672,-.341,-.343,-.724,-.09,-.141,-.485,-.68,-.361,.354,-.82,-.068,-.718,-.122,.011,-.572,.533,.043,-.028,-.801,.261,-.219,.776,-.456,-.107,-.348,.678,-.525,-.547,-.608,.718,.094,-.128,.667,.355,-.011,.644,.399,-.712,.737,-.166,-.155,.325,.725,-.738,-.611,.143,.312,-.717,-.066,-.291,.666,.349,-.153,.682,-.369,-.389,-.408,-.764,-.093,.379,-.681,-.731,.676,-.384,.099,.688,-.236,-.504,-.711,-.109,.078,-.226,-.856,-.312,-.474,-.576,-.709,.147,-.704,.404,.354,.802,-.02,-.354,.394,.471,-.462,-.447,.46,.491,.458,.294,.348,.693,-.88,-.46,.726,-.363,-.077,-.834,-.554,-.584,.55,-.198,-.218,.746,-.582,-.646,.402,-.36,.475,.691,-.006,-.142,-.798,-.674,.718,.005,.097,-.269,.335,.544,.62,-.44,.252,-.607,-.381,.299,.568,-.286,.447,-.085,-.344,.681,.66,.371,-.263,.652,.349,-.733,-.699,.119,-.247,-.111,.907,-.789,.661,-.405,.147,-.097,-.373,.669,-.625,.471,-.108,.639,.449,-.124,-.394,.65,.247,.191,.873,-.342,.186,.788,-.646,.714,-.243,.052,.207,-.816,-.578,.038,.527,.526,-.671,.264,.065,-.196,.802,-.428,.359,-.302,.61,-.044,.074,.688,-.394,.794,-.302,-.347,.809,-.054,-.645,-.444,-.141,-.652,.13,-.772,.187,.798,-.693,.463,-.751,-.105,.399,-.794,-.05,.019,.543,.516,-.293,-.809,.068,.477,.092,.491,.166,-.664,.45,-.558,.469,.173,.726,.036,-.204,-.717,-.137,-.297,.276,-.753,.269,.073,-.081,.714,.541,-.647,.059,-.702,.1,-.246,.105,.899,-.079,.248,.781,.188,.172,.714,.33,.524,-.68,-.249,.023,.907,-.111,-.156,.782,-.553,-.083,-.212,.707,.267,-.749,.284,-.373,.669,.249,.482,.651,-.551,-.708,-.229,-.007,-.273,-.8,-.524,.063,.909,-.321,.565,.6,-.326,.626,.477,-.193,.393,.711,-.52,.728,.056,-.129,-.64,-.215,-.61,.52,.649,-.417,.432,.49,.345,.109,-.897,-.015,.145,.906,-.261,.695,-.366,-.209,.02,-.873,-.44,-.283,-.807,.088,.13,-.835,.194,.5,.156,.45,.326,.725,-.731,-.716,-.146,-.312,.141,.888,-.804,-.495,.399,.344,.695,.21,-.008,-.309,.588,.379,-.302,-.817,.022,-.056,-.7,.418,.712,-.286,.026,-.246,.265,.582,-.717,-.127,-.296,-.227,-.803,.175,-.094,.765,.298,-.67,.288,-.23,-.049,.914,-.224,.406,-.279,.585,.448,-.221,.562,-.681,-.287,.134,.146,.694,.363,.016,-.887,-.388,-.23,.143,.624,.215,.782,-.743,-.526,-.572,.213,.677,-.442,-.107,.066,-.865,.121,-.625,-.102,-.881,-.644,.363,-.596,-.305,.749,.199,-.417,.436,.404,.183,-.801,-.64,.125,.896,-.321,.47,.735,-.305,-.586,-.561,-.084,.639,.445,-.372,-.109,-.774,-.802,-.666,.32,-.425,-.629,-.13,-.801,.474,-.653,.239,-.307,-.766,-.58,.345,.811,-.032,-.599,.491,-.439,.611,-.528,-.382,.537,-.541,.306,-.221,.886,-.195,.648,-.392,.225,-.662,.32,-.001,-.61,.063,.342,.692,-.345,.075,.518,-.181,.509,.661,.369,-.177,.633,-.083,.367,.694,.075,-.647,-.22,-.82,-.513,.523,.643,-.055,-.268,-.712,.323,-.702,-.19,.118,-.28,-.227,.65,-.235,-.86,-.259,-.549,.612,-.183,-.699,-.298,-.23,-.415,.7,.143,-.699,-.263,-.007,-.479,.546,.241,.11,.351,.594,.252,.78,.186,-.657,.234,-.721,.092,-.539,.583,-.173,.797,-.764,.5,-.69,.069,-.473,.626,-.585,.273,.734,-.84,-.091,-.755,.328,.186,.805,-.857,-.714,.04,-.009,-.684,-.327,-.051,-.463,-.575,-.751,.385,-.624,-.87,-.347,-.769,-.486,-.269,-.834,-.332,-.555,.573,-.432,-.527,.581,-.597,.706,.078,-.55,-.552,.599,-.007,-.344,-.502,.525,-.589,-.367,-.681,-.453,.703,-.415,.455,-.646,-.638,-.71,-.228,-.061,.221,-.755,.304,-.242,-.865,-.14,-.284,-.308,.641,-.205,-.665,.43,-.604,.404,-.793,.658,.38,-.153,.32,-.455,.574,.007,-.918,-.18,.716,.105,-.226,-.008,.911,-.879,-.096,.036,.688,-.074,.935,-.855,-.236,.506,.483,.694,-.223,-.482,.498,-.001,.499,.306,-.336,.63,.351,-.608,.431,-.097,.881,-.86,-.39,-.131,.603,.501,-.167,.521,.171,-.801,-.65,-.164,-.763,-.791,-.513,-.653,-.308,-.704,.111,-.201,-.649,-.424,-.077,.246,.873,-.156,-.212,.752,.271,-.249,-.797,-.567,.328,.712,.226,.167,-.898,-.265,.218,.799,.182,-.013,-.874,.097,-.117,.507,.521,.686,.239,-.638,-.286,.733,-.527,.347,-.656,-.871,-.564,.433,-.888,-.133,.455,.549,.138,-.907,-.238,-.708,-.229,-.035,-.671,.035,-.649,-.647,.333,-.634,-.063,-.891,.04,-.47,.501,.307,.696,.209,-.254,-.467,.36,.398,.517,-.33,.488,-.183,.886,-.291,-.714,-.031,.069,-.07,.892,.01,.302,-.67,.386,.574,-.364,-.854,-.171,.175,.64,-.23,-.771,-.687,-.097,.034,.689,.011,-.884,.06,-.257,-.553,.532,.279,.405,.513,.468,-.687,.171,.065,.842,.162,.533,-.621,-.464,.346,.23,.545,.175,.883,-.327,-.644,-.45,-.302,-.715,-.098,-.338,-.006,-.357,.683,.101,.253,.633,-.638,.422,-.387,-.035,.738,.347,-.291,-.733,-.708,.492,.161,.456,-.696,-.313,-.167,.369,.7,-.821,-.32,.713,-.557,.659,-.488,-.087,-.207,-.276,.673,-.329,-.789,.071,.015,.785,.287,.058,-.296,.699,-.328,-.73,.251,-.054,-.79,-.765,-.617,-.508,-.165,.66,.383,-.092,.243,.376,.545,-.718,-.143,-.067,-.477,-.052,.524,.348,.791,-.389,-.467,-.712,-.21,-.064,-.91,-.173,-.467,-.669,-.476,.158,.774,.264,.134,.862,-.704,.491,-.17,.529,.148,-.911,-.151,.038,.912,-.184,-.239,-.676,.394,-.072,-.898,.013,.683,.236,-.65,-.476,-.68,.042,.183,.8,-.874,.136,.146,.659,-.709,-.17,.06,-.615,-.344,-.628,.25,.795,.161,.222,-.38,.649,.012,.328,.615,.304,-.291,.644,.028,.526,.527,-.548,-.441,-.731,-.656,.238,-.73,.258,.303,.563,.659,.013,.293,.694,.259,-.426,-.266,.816,-.38,-.365,-.797,-.141,-.093,.912,-.74,-.368,.812,-.277,.521,.507,.207,.061,.518,.528,.7,.058,.153,-.267,-.814,-.465,.117,.28,.619,.068,.902,-.876,-.378,-.658,.324,-.669,.298,-0,-.251,-.803,.155,-.466,.449,.348,.702,.157,-.418,-.402,-.409,.543,.642,.31,-.804,.065,.902,-.627,.679,-.218,-.58,.255,-.482,.583,-.668,-.381,-.038,-.649,.287,-.738,-.679,.134,.148,-.233,.635,.387,.693,-.158,-.582,-.621,.481,-.117,.281,.734,-.615,-.638,-.439,-.368,-.634,.284,-.804,-.266,.396,.522,-.473,.693,.016,.529,.633,-.425,.3,-.834,.04,.065,.841,.164,-.115,.887,-.349,-.648,.264,-.757,.713,-.267,-.303,-.685,-.085,.211,-.692,-.231,.151,.173,.831,-.77,.619,.36,.145,.72,-.217,-.293,.293,.737,-.766,-.548,-.421,-.776,.263,-.751,-.729,-.704,.098,.003,.544,-.65,-.303,-.106,.219,.639,-.078,-.772,-.831,-.361,-.753,.153,-.608,-.201,-.818,.388,-.803,-.106,.145,-.81,-.626,.662,-.462,-.016,-.387,.769,.026,.703,.118,-.457,-.055,.861,-.521,.642,-.124,-.862,.655,-.462,-.323,.688,.105,-.68,-.271,-.754,-.684,-.146,.832,-.754,-.708,-.265,-.227,-.65,-.02,-.808,-.018,.909,-.588,.173,.582,.456,.604,.509,-.444,.124,-.067,.704,-.576,.465,-.801,.322,-.84,-.082,-.406,.55,.335,-.587,-.498,.174,-.649,.052,.272,-.575,-.372,-.72,.053,-.913,-.068,.26,-.729,.322,.362,-.646,-.864,-.356,.787,.036,.566,-.308,.438,.188,.636,.402,.688,.256,-.118,-.329,.728,-.507,.682,.017,-.757,.476,-.082,.537,-.68,-.254,-.427,-.137,-.877,-.349,.699,.087,-.599,.708,.096,-.421,.555,.584,-.603,.701,.123,-.472,-.681,.093,-.511,-.07,.777,.286,.203,.791,-.725,.693,.222,-.128,-.4,-.717,.174,.536,.604,-.57,.287,.682,.298,.145,-.695,.415,.566,-.509,-.603,.035,.91,-.151,.464,.596,.2,-.154,.821,-.82,.474,.703,-.046,-.298,-.684,.348,.231,.012,.661,.572,-.521,.267,-.075,.912,-.179,-.659,.278,-.571,.237,.608,.404,-.655,-.042,-.729,.036,.482,.549,.183,.781,-.598,.319,-.426,.587,.085,-.224,.707,-.469,-.557,-.792,-.696,.049,.131,.022,.901,-.369,-.276,.15,.606,-.153,.902,-.168,.348,-.37,.595,-.461,-.633,-.609,.406,-.792,-.075,-.563,-.505,.244,.132,-.92,-.178,.03,-.791,.286,-.448,.649,-.752,-.307,-.815,.017,.47,-.743,-.162,.715,-.114,-.49,.677,-.302,-.524,-.706,.123,-.162,-.101,.581,.479,-.57,-.552,.102,.621,-.509,-.38,-.643,.141,-.829,-.714,.054,-.146,-.283,.839,-.024,.474,-.705,-.417,-.057,-.107,.717,.682,-.221,-.563,-.71,-.149,-.358,.39,.292,.49,.728,-.047,-.431,.457,-.57,.382,-.414,.763,-.058,.533,-.643,.105,-.251,.772,.211,.52,.606,-.76,.7,.119,-.499,.482,-.677,.166,.614,.484,-.521,.558,-.074,.456,.279,-.813,.149,-.266,-.475,.585,-.041,-.914,-.047,-.68,.194,-.278,.708,.148,-.301,.57,-.623,-.275,-.631,.123,.288,-.719,-.106,.011,.657,.364,-.696,-.223,-.762,-.724,-.529,.529,-.829,-.605,.348,-.845,-.22,.58,.438,.652,.399,-.586,.674,.2,-.718,.722,0,-.392,.69,.258,-.065,-.088,.613,.462,.48,-.631,-.605,-.205,-.124,.677,-.01,-.798,-.737,.637,.448,-.397,.359,.43,.443,-.033,.904,-.073,.17,.836,-.83,.708,-.146,-.5,.067,.895,-.019,-.586,-.214,.414,.621,-.221,-.844,.685,-.389,.021,.105,-.284,.698,-.718,.013,-.112,.017,-.921,-.09,.161,-.286,.689,.42,-.581,.41,-.056,-.782,-.798,.393,-.094,.598,-.307,.707,-.852,-.516,-.378,.45,.407,.55,.318,.556,.593,-.437,-.14,.844,-.762,-.676,-.261,-.439,.328,-.773,-.571,-.038,-.881,.07,.623,-.095,.387,.167,.811,-.88,-.701,-.276,-.083,-.662,-.007,-.705,.708,.134,-.142,-.712,.108,-.108,.74,-.116,-.039,-.65,.356,-.544,-.265,.513,.463,-.507,-.471,-.848,.657,.391,-.245,-.639,.1,-.853,-.565,-.397,-.732,-.666,-.335,.151,.689,.257,-.041,.137,.863,-.721,.145,.823,.183,.544,-.637,-.385,.575,-.48,.305,-.622,.425,-.633,.226,-.277,.672,.741,-.043,-.106,.692,-.381,-.112,.52,-.69,-.053,.505,-.693,-.34,.083,.943,-.721,.431,-.621,-.745,-.537,-.634,-.247,-.348,-.627,.391,.457,.668,.117,.37,.633,.276,-.49,-.595,-.61,-.517,.594,-.507,-.479,.716,-.312,.411,-.676,.292,.222,.851,.065,.403,-.702,-.638,.213,.266,.594,.568,.565,-.624,-.381,.772,.037,.661,-.474,-.196,.589,.505,-.781,-.329,-.691,-.762,-.189,.015,.665,.42,.478,.365,-.636,.424,-.417,-.162,-.806,-.624,.467,-.707,.11,.683,-.1,.279,-.275,-.746,.267,.418,-.78,-.028,.555,-.645,-.026,.406,-.61,-.851,.55,-.646,-.287,.701,.037,.168,-.625,.391,-.705,.045,-.811,-.675,.102,.909,-.196,-.71,-.14,.07,-.218,-.321,.662,-.546,-.479,.321,-.706,-.097,.106,-.478,-.617,-.595,-.575,.426,-.867,.514,.485,.241,-.317,-.077,.638,.022,.829,.204,.073,.939,-.856,-.684,-.03,-.571,-.584,.552,-.157,-.651,-.033,-.782,.726,.012,-.333,.467,.269,.44,-.455,.698,.067,.723,-.037,-.462,.642,.441,-.272,-.475,-.641,.185,.131,-.262,.699,-.544,-.502,.299,.247,-.862,-.339,-.443,.752,-.278,-.432,-.456,.481,.708,.083,-.44,-.506,.596,-.726,.333,-.113,.633,-.404,-.114,.591,.715,-.013,.12,-.167,.899,-.256,.656,-.372,-.528,-.41,.377,.438,-.528,-.39,.426,.602,-.323,.376,-.46,-.549,.372,.578,.35,.237,.582,-.527,.232,-.705,.122,-.055,.412,.762,-.042,.453,-.743,-.304,.717,-.174,-.413,.38,.727,.144,.093,.089,.681,-.256,.627,.381,-.701,-.121,.143,-.257,-.854,-.07,.634,.044,.327,.386,.809,-.238,-.213,-.877,-.105,.734,-.027,-.215,-.495,-.651,-.437,-.721,-.105,-.154,.107,.828,-.516,-.385,-.644,-.781,-.02,.463,.561,-.538,-.561,.201,-.544,.532,.129,-.473,-.078,.533,-.642,-.084,.333,.355,.696,-.859,.331,-.499,.538,.399,-.714,-.62,-.125,.907,-.263,.437,.19,.494,-.13,.805,-.553,-.664,.149,-.687,-.48,-.378,.489,-.551,.604,-.13,-.191,.779,-.737,-.384,.28,.497,.704,.151,-.052,.082,-.818,-.623,-.702,.07,-.267,.619,.269,.219,-.47,.634,-.524,-.499,-.226,.51,-.298,.715,-.613,-.71,.027,-.245,.697,-.359,-.213,.297,-.815,.127,-.349,-.8,-.234,-.139,-.896,-.196,-.517,-.526,.313,.717,-.235,-.302,.109,.476,.542,.018,.77,.309,-.671,-.22,-.498,.446,.039,.53,.639,.098,.296,.491,-.139,.527,-.201,-.796,-.634,.416,-.407,.541,.336,.653,.285,.513,-.232,.511,.432,-.703,-.575,-.466,.577,.226,-.267,.806,.14,.39,-.702,.26,-.483,-.533,-.789,.293,.735,-.701,.544,-.661,-.22,.072,.866,.097,-.694,-.241,.117,-.212,.654,.384,-.145,.906,-.214,-.148,-.873,.04,-.11,-.38,.665,.36,.811,-.083,.662,-.429,-.39,.12,.885,-.858,-.643,-.203,-.603,-.685,.2,.08,-.251,-.849,-.288,.602,-.577,.01,.733,-.171,-.239,.423,-.703,.21,.697,-.357,-.266,-.001,.985,-.734,.094,-.882,-.388,-.193,-.834,.119,.172,.043,.675,.627,-.419,.255,.7,.182,-.199,-.28,.723,-.621,-.464,-.668,-.491,.647,-.063,-.876,-.328,-.82,-.149,-.417,-.571,.395,.671,.322,-.231,.426,-.77,-.292,-.014,-.797,-.743,.362,-.644,-.868,-.562,-.258,.436,-.543,-.547,.218,-.002,.845,.162,-.166,-.848,.101,-.649,-.028,.311,-.151,.477,.532,-.364,.529,.386,.539,.033,.45,.324,-.824,.01,.182,-.869,.067,-.494,-.559,-.691,-.558,-.607,-.073,-.567,-.552,.116,.61,.258,.245,-.41,.671,-.596,.351,.156,.568,.727,-.062,-.445,-.384,.362,.464,.728,-.045,-.41,.732,-.18,-.08,.676,-.2,.294,-.694,-.255,-.345,.629,-.515,.065,-.095,-.111,.711,.217,-.772,-.71,-.063,-.026,.706,-.333,-.789,-.427,-.154,.793,-.886,.614,-.477,.214,.734,-.163,-.083,-.33,.202,.562,.072,-.088,.714,.74,-.146,-.211,.707,-.087,.174,.566,.568,-.616,-.689,-.03,-.496,-.58,-.532,-.425,.708,.133,-.097,-.568,.443,-.869,-.093,-.598,.543,.287,.739,-.738,-.038,.757,.324,.489,.219,.437,-.242,.748,-.504,-.263,.729,-.613,-.057,.902,-.064,.472,.726,-.181,.423,-.114,.583,.171,.788,-.592,-.669,.059,-.657,-.431,.482,.362,-.146,.808,-.634,-.456,-.04,.541,.199,.462,.52,.211,-.758,-.759,.701,-.23,-.439,.051,.223,.647,.171,-.906,-.161,.342,-.826,-.06,-.264,-.828,.054,-.115,.883,.026,.657,.264,.132,-.635,-.002,-.868,.658,-.453,.035,.579,-.345,-.858,.033,.719,.371,-.708,.089,-.029,-.656,.041,.258,-.715,-.006,-.194,.37,.729,-.487,.644,-.294,-.688,.366,-.393,.575,-.673,.15,-.559,.699,.173,.006,-.065,-.915,-.097,.723,-.228,-.025,.266,.455,.494,.581,-.425,-.694,-.475,.714,-.209,-.175,.302,.598,-.561,.102,.395,.684,-.403,-.017,.632,.379,-.784,-.617,-.335,.32,-.529,-.475,-.746,-.18,.896,-.254,-.022,.209,.653,-.286,.683,.309,-.441,-.721,-.39,-.707,-.016,.108,.134,-.299,.692,-.426,.056,.542,-.125,-.115,.705,-.554,-.143,.461,-.647,.106,-.803,-.03,-.11,.72,.688,-.103,-.682,.653,.347,.073,-.688,-.129,-.488,.119,.824,-.558,-.275,.499,.467,.619,.427,.075,.608,-.054,.399,-.7,.056,-.3,-.714,-.025,.067,-.628,-.487,-.176,.221,-.737,-.835,-.186,-.658,.451,-.451,.336,.424,.584,.537,-.672,-.699,.124,-.25,.502,.602,.12,.068,.749,.328,-.431,.665,-.686,-.579,.514,-.572,.18,-.84,.175,.698,-.004,-.662,.029,-.915,-.066,-.432,.648,.191,-.6,-.317,-.699,-.485,-.518,-.817,-.442,.66,-.511,-.572,-.468,-.611,.591,.552,-.245,-.478,-.694,-.033,-.648,-.402,-.403,-.688,.119,-.429,-.425,.757,-.095,-.662,.35,-.079,.574,-.344,.405,-.643,-.113,-.698,.291,.731,-.637,.072,.814,.231,-.203,-.323,.665,-.057,.811,.234,-.111,-.188,.705,-.626,-.217,-.683,-.399,.538,.349,.147,.86,-.38,-.01,.417,.579,-.455,.648,.148,.157,.896,-.134,-.149,.834,-.411,.285,.618,.366,.184,-.39,.657,.16,.277,.608,-.691,-.309,-.292,.545,.525,-.856,-.703,.156,-.125,.425,-.72,-.54,.241,-.566,.526,.426,.668,-.822,-.549,-.558,-.473,.092,-.773,-.804,-.113,-.904,-.134,.703,-.067,-.603,-.636,-.314,-.576,-.157,-.758,.307,-.659,.078,-.729,-.073,.394,.584,-.422,.672,-.74,-.602,-.507,-.373,-.016,-.83,-.584,.57,-.635,-.104,-.531,-.639,-.263,-.596,.503,-.412,-.068,-.789,.271,-.061,-.8,.253,-.646,-.114,-.678,-.65,.384,-.234,-.38,-.774,-.293,-.435,-.297,.557,-.206,.765,-.766,.278,.618,.37,.616,.226,.258,-.065,.525,.52,-.593,-.1,.407,.17,-.907,-.169,-.32,.705,-.612,.436,-.736,.09,-.637,-.416,-.438,.328,.328,.513,-.461,.502,.316,-.298,-.822,.004,.546,-.664,-.125,.228,.657,.36,-.678,-.106,.231,.291,.653,.322,.696,.224,-.345,.621,.478,-.432,-.367,.431,.445,.64,.272,.174,.709,-.118,-.522,.149,-.439,.641,-.313,-.735,.256,.267,.39,.526,.711,-.178,-.44,.331,.842,-.244,-.466,-.568,-.766,-.69,-.33,-.195,-.398,-.769,-.179,.635,-.527,-.193,-.202,-.313,.668,-.086,.592,.477,.68,-.025,-.784,.708,.071,-.482,.697,.133,-.573,.738,-.169,-.19,-.135,.902,-.129,.221,-.887,-.133,.043,-.882,-.414,.704,-.088,.205,-.681,.188,-.334,.43,.709,-.465,-.265,-.854,-.105,-.638,-.204,-.623,-.508,.604,.11,.066,-.835,-.558,.601,-.313,-.797,-.272,.839,-.005,-.374,.726,.168,.575,.477,.125,.056,.975,-.741,.402,-.748,.123,-.153,.891,-.057,-.516,.243,.399,.245,-.821,.166,.714,-.214,-.386,-.031,.903,-.067,-.114,-.883,-.351,.017,1,-.783,-.58,.501,-.685,.271,-.081,.657,-.692,-.047,-.463,-.238,-.796,.183,-.366,-.778,-.333,.684,.131,-.695,-.187,-.533,.578,-.026,.98,-.747,-.031,.894,.019,.268,-.848,-.381,.434,.453,.369,-.254,.776,.203,-.262,.406,.521,-.112,.431,.564,-.174,-.08,.685,.102,.781,.277,.67,.336,-.083,-.632,-.117,-.811,-.637,.209,-.831,-.257,-.764,-.674,-.26,.735,-.728,-.457,-.11,.549,-.542,-.47,.336,.686,.259,-.279,.648,-.18,.348,-.452,-.663,-.563,-.234,-.718,-.886,.59,-.321,-.835,-.483,-.571,.313,.557,.599,-.088,.119,-.837,.188,-.249,-.394,.633,-.068,-.855,.142,-.492,.668,.009,-.493,-.656,.068,.097,-.894,-.322,-.71,-.256,-.236,.698,.179,.024,.693,.221,-.136,-.148,-.805,.226,.489,-.715,-.274,-.093,-.907,-.144,-.47,-.655,-.521,-.271,.572,.419,.019,-.92,-.164,-.163,.562,.472,-.143,-.036,.69,-.558,-.607,-.214,-.478,-.685,-.377,.482,-.721,-.009,.575,.491,-.833,.599,-.31,-.812,.664,.376,-.014,.374,-.749,.169,-.579,-.288,.407,-.425,.698,-.469,-.591,.026,.382,.72,.059,.045,-.349,-.623,.395,-.143,.552,.486,-.57,.528,-.56,-.215,-.771,-.702,.645,-.387,.238,.577,-.62,-.056,-.202,-.211,.677,-.591,-.559,-.215,.724,-.256,-.17,-.213,.47,.512,.622,-.228,-.824,.495,.627,-.777,-.656,.355,-.28,.207,-.895,-.216,.306,.387,.502,-.653,-.249,.282,.674,.223,.106,.207,.796,.196,-.39,.216,.52,-.685,-.079,-.527,.665,.387,-.441,.733,-.049,-.349,-.317,-.805,-.362,-.63,.35,.146,-.647,.4,-.179,-.598,.329,-.883,-.544,.079,.425,.615,-.243,-.837,.036,-.864,.129,-.119,-.684,.43,.134,.72,.342,-.692,.202,-.058,-.232,-.791,.196,-.208,.753,.271,-.721,.006,-.042,-.357,-.692,-.694,-.69,-.237,.153,-.525,-.589,.181,-.618,-.35,-.609,.103,.813,.222,.065,-.807,.254,-.604,-.284,-.73,.47,-.725,-.336,-.465,.598,.201,-.046,-.765,-.888,-.561,-.463,.315,.37,.753,.104,.561,-.199,.466,.386,-.787,-.375,.065,-.806,.256,.636,.45,-.398,.711,.118,-.115,.552,-.472,.346,.113,.861,.096,.059,.899,-.351,.735,-.092,.027,-.6,.485,-.491,-.336,-.204,.628,-.224,-.237,.671,.656,-.426,-.431,.536,.421,.256,.555,-.129,.471,.037,.155,.674,.013,.309,.621,.704,-.094,-.576,.105,.567,.488,.407,.52,.346,-.668,.295,-.319,-.365,-.705,-.642,.523,-.591,-.563,-.454,.729,-.368,-.264,.728,-.611,-.404,.672,.207,-.007,.89,.036,-.599,.332,-.877,-.165,-.688,.409,-.229,.872,-.098,-.19,-.727,.342,.274,.815,-.386,.079,.964,-.791,.466,-.737,-.005,-.438,.747,-.085,-.635,-.459,-.329,-.302,.707,-.869,.671,-.445,-.161,.07,.285,.627,-.661,-.341,.167,-.404,.235,.501,.677,.177,-.716,-.179,.791,-.728,.386,.468,.399,.672,-.436,-.242,.541,.644,-.28,.359,.75,.126,-.598,-.548,-.233,-.31,.422,.487,-.233,.853,.01,-.015,-.919,-.148,.446,-.392,.53,-.658,.347,-.46,-.33,-.511,.527,-.657,.335,-.483,.145,-.285,.694,.61,-.575,-.142,.231,.772,-.499,.05,.671,.414,.447,.527,.295,-.56,-.178,.451,-.006,.696,.395,.044,.901,-.355,.041,-.751,.353,-.141,.84,-.818,.584,-.317,-.883,.069,.77,.299,-.34,-.775,.098,-.546,.393,.273,-.014,.507,.537,.109,.912,-.244,-.497,.662,.009,.656,-.163,.335,-.334,-.705,-.701,-.698,-.201,-.389,-.446,-.683,-.512,-.677,.178,-.488,-.108,.854,-.419,-.671,.263,-.266,-.391,.781,-.089,.568,.321,.276,-.431,-.05,.563,-.674,-.149,-.525,-.21,.833,-.382,.61,-.337,-.736,-.391,.206,.524,-.618,-.368,.289,.666,-.457,-.192,.528,.437,.258,.119,.911,-.752,.358,.718,-.54,.135,-.796,-.689,-.199,-.78,.243,-.538,.435,.253,-.514,-.665,-.221,.7,.162,.03,.269,.726,.261,-.562,.361,.27,-.019,.103,.684,.736,-.138,-.075,.182,-.755,-.809,-.628,-.189,-.701,.657,.388,-.175,-.681,-.013,-.585,-.253,.74,-.521,-.079,-.913,-.093,.666,.109,-.826,.459,.629,-.864,.315,.173,.583,.667,-.456,-.213,.545,-.658,-.231,-.646,-.225,.305,.257,-.782,.235,-.655,-.104,-.65,-.411,.087,.545,.582,-.582,-.365,.299,.735,.222,.682,.289,-.109,-.091,-.858,.122,-.228,.705,.326,-.398,-.626,-.798,-.537,.229,.383,.14,.534,.498,-.625,-.48,-.083,-.521,-.662,-.167,.515,-.678,.045,.511,-.655,.151,.019,.808,.251,.7,.181,-.135,.342,.488,.421,-.16,.903,-.202,.683,.265,-.555,.664,-.377,.18,.448,.187,.487,.678,-.015,.262,-.043,.815,.229,.73,.009,-.221,.184,.044,.672,.087,-.593,.537,-.717,-.007,.039,.498,-.709,-.029,.17,.339,.583,.653,.41,-.31,.054,-.771,-.848,.321,.444,.462,-.538,-.359,.432,.407,-.518,.48,.571,.448,.171,-.222,.575,.44,-.621,-.483,-.015,.586,.557,-.175,.587,.168,.338,-.593,-.555,-.251,-.637,.288,-.789,-.628,.029,.324,.676,.307,-.081,-.122,.84,-.655,.124,.906,-.166,.668,.17,.193,-.64,.374,-.607,.162,-.704,.401,.578,.551,-.579,.404,.66,.206,-.436,.757,-.335,.528,.095,.442,-.499,.535,.219,-.608,.504,-.059,.022,-.789,-.764,.703,.166,-.184,-.551,-.394,.392,.582,.566,-.13,-.113,.843,-.874,.446,-.619,-.704,.655,.059,.277,.41,.729,.084,.005,.916,-.233,.091,.912,-.271,-.472,-.705,-.051,-.493,-.515,.365,-.716,-.233,-.213,-.693,-.007,-.469,.01,-.854,-.508,.715,.102,-.117,-.018,-.604,.537,-.482,-.696,-.252,-.483,.655,-.445,.658,.004,.299,-.551,.603,-.38,.532,-.627,.156,-.671,.232,-.445,-.315,.717,-.765,.52,-.645,.149,.708,.075,-.464,.41,-.745,-.48,.138,-.881,-.366,.043,-.624,.512,-.099,-.9,-.244,-.083,-.876,-.405,.333,-.789,.15,-.613,-.236,-.738,.729,-.066,-.435,-.017,.262,.635,-.368,-.791,-.201,-.017,.951,-.675,-.355,-.758,.147,-.133,.65,.414,-.137,.805,.222,-.071,-.806,-.696,.266,-.874,-.164,-.017,.554,.509,.522,-.676,-.298,-.67,.23,-.5,-.086,-.847,.155,-.168,-.886,-.222,.606,-.57,.014,-.568,-.313,-.876,-.403,.742,.087,-.631,-.284,.321,.428,.491,.35,-.564,-.589,-.301,.56,-.392,.396,-.003,-.884,.062,-.342,.7,-.81,-.097,.753,.317,-.449,-.731,-.144,-.2,-.764,.277,-.14,.587,.464,.565,-.348,.417,-.027,-.473,.635,.719,-.133,-.444,-.606,-.205,-.824,-.706,-.044,-.381,-.667,.297,-.243,.234,-.085,.673,-.202,-.877,-.074,-.685,.241,-.021,.223,.391,.547,.622,-.56,-.114,.501,-.355,.497,-.141,.555,.484,-.705,-.243,-.022,.393,-.35,.576,.057,.915,-.869,.377,.286,.501,-.59,-.425,-.612,.731,-.002,-.209,-.693,.197,-.211,.661,.368,-.2,.662,.334,-.698,-.328,.706,-.647,-.168,-.884,-.051,-.698,.142,-.004,.043,-.527,.597,-.363,-.012,.604,.394,.431,.416,.726,.039,-.187,-.609,.512,-.133,-.331,-.723,-.66,-.651,-.405,.08,.666,.182,.188,.709,.13,-.089,-.588,-.176,.418,.666,-.369,-.477,-.147,.554,.483,-.203,.768,-.775,.01,-.23,.71,-.705,.08,-.222,.061,.913,-.29,-.614,.451,-.563,.676,.31,-.221,-.132,-.844,.133,.676,.175,-.734,-.043,.901,-.034,.187,-.744,-.852,-.532,-.613,.057,.486,.707,-.363,.086,.947,-.838,-.648,-.322,.257,-.067,.812,.23,-.693,-.311,-.283,-.187,-.317,.67,.576,-.343,.402,-.307,-.829,-.191,.689,.085,.181,.698,.194,-.234,.437,.218,.486,-.184,-.76,-.778,.159,-.877,-.373,.151,.849,.114,.195,.865,.032,-.146,.687,.383,-.23,-.206,.671,.135,-.914,-.142,.081,-.879,.076,-.71,.011,.078,-.646,.242,.184,.713,-.118,.109,.698,.166,-.451,-.277,.836,-.342,-.131,.82,-.622,-.678,-.086,.233,.028,.875,-.473,-.697,-.245,.085,-.541,-.557,-.505,-.692,-.289,-.312,.681,-.206,-.585,.059,.274,.632,-.441,-.435,.491,-.179,.776,-.628,.465,.463,.325,.125,.782,.267,-.129,-.037,.694,.491,.716,-.292,-.309,.832,-.058,-.172,-.842,-.458,-.46,-.692,.065,.58,-.6,-.32,.656,.035,-.872,.475,-.572,-.724,.127,.84,.153,-.453,.552,.278,.518,-.626,-.505,.559,.474,.169,.285,-.077,.65,.513,.394,.313,.674,-.433,-.235,-.089,.707,.379,.219,.76,-.607,.301,.701,.266,-.494,.078,.481,-.112,.822,-.548,.197,-.871,.044,-.21,.626,.408,.533,.643,-.17,.468,-.209,.546,-.637,.271,.196,.023,.062,.694,-.722,-.001,-.051,-.474,-.697,-.029,.173,-.789,-.69,.423,.771,-.171,.052,.775,.297,-.095,.891,-.699,.319,.558,.394,.541,.631,-.173,-.026,-.577,.561,.67,.329,-.6,-.376,-.713,.218,.089,.945,-.836,.102,-.763,-.853,-.564,.589,-.219,.013,.913,-.18,-.689,.002,-.507,-.652,-.092,.307,-.644,-.127,-.676,-.417,-.728,-.451,-.654,-.112,-.648,.205,-.794,-.647,.571,.558,-.558,.694,.194,-.471,.076,.692,.391,-.237,-.854,-.027,.274,.849,-.009,-.523,.642,-.069,-.261,.224,.588,-.277,.728,-.67,.517,-.613,-.538,-.611,.117,.322,.063,-.872,.1,.299,-.856,-.263,-.676,-.01,.232,-.125,-.413,.652,-.628,.462,-.161,.026,-.723,.391,.638,-.421,-.506,.506,-.298,.509,.14,-.897,-.054,-.607,-.203,-.822,-.271,-.768,.224,.654,.405,-.203,.154,-.823,-.579,-.248,.677,.347,.68,-.289,-.498,.076,-.915,-.087,-.395,.191,.526,-.282,-.802,.111,-.381,-.04,.597,.262,.864,-.125,.673,-.076,-.784,.609,.497,-.494,-.314,-.771,.172,-.702,-.068,-.409,.53,-.505,.355,-.717,-.194,-.177,-.682,.172,-.313,.417,-.665,.306,.237,-.849,.112,-.19,-.334,.665,-.558,-.497,.28,-.591,-.018,.397,-.572,-.484,-.576,-.664,-.406,-.197,.519,-.673,.052,.525,-.104,.497,.12,.817,-.518,-.201,.261,.603,-.541,.618,-.104,-.717,-.167,-.093,.064,-.799,-.713,-.47,.715,-.168,-.638,-.415,.144,.306,.783,-.424,.277,.777,.168,-.405,-.765,-.166,.687,.221,-.538,.112,-.788,-.734,-.625,-.137,-.829,-.666,-.071,.274,-.311,.709,-.618,-.009,.86,.127,-.53,.537,.155,.244,.746,-.88,.119,.198,.645,-.37,.043,.586,-.582,-.325,-.76,.569,.591,-.367,.352,.488,.413,.386,-.74,.173,.046,-.922,-.167,-.556,.212,.364,-.36,-.729,-.596,.086,.839,.168,.639,-.409,-.537,.438,-.762,-.274,.417,.743,.031,.392,.804,-.221,.282,-.819,-.466,.221,.423,.532,.325,.776,.12,.612,-.397,-.655,.708,.136,-.137,-.129,-.75,-.871,.734,-.183,-.225,.005,.709,.381,.74,-.138,-.215,-.61,.493,-.249,.131,-.83,-.564,.427,-.62,-.763,.734,-.185,-.138,.69,-.175,-.581,-.041,-.885,.059,-.353,-.752,.167,.091,.744,.328,-.481,.469,.318,.135,-.346,.679,.54,-.528,-.643,-.462,.733,-.252,-.689,-.33,-.25,-.403,-.373,.559,-.673,.298,-.028,.138,-.701,.408,-.545,.615,-.141,-.123,-.806,-.656,.48,-.714,.032,.542,.484,.192,-.552,.552,-.611,-.116,-.659,.463,.665,-.299,-.602,.686,-.368,.072,.152,.867,-.365,.216,.272,.59,-.199,-.235,.678,-.032,-.489,.626,.615,-.361,-.697,-.031,-.851,.162,-.553,-.404,-.788,.575,.354,.241,-.229,.079,.641,.686,-.391,-.216,.214,.799,-.439,-.455,-.707,-.384,.463,.666,-.526,-.634,.439,-.184,.698,-.344,.038,-.091,-.86,-.466,.157,-.827,.211,.495,-.559,.346,-.438,-.572,-.839,.597,.506,.002,-.373,-.774,-.336,-.145,-.381,.659,-.068,.666,.419,.024,-.458,.642,-.686,-.229,-.429,.713,.072,-.392,.631,.465,-.272,-.518,-.379,.447,-.644,-.202,-.596,-.624,.388,.105,-.339,.779,.124,.333,.624,.321,-.683,.186,.1,.691,-.281,-.443,-.633,.432,-.383,-.199,-.424,.635,-.709,-.237,-.301,.591,-.584,.049,.044,-.579,.552,-.004,-.916,-.189,-.589,.391,.199,-.506,.147,.443,-.648,-.352,-.465,.526,.267,.373,-.516,-.661,-.074,.639,.453,-.091,.221,.86,.02,-.184,-.349,.662,-.399,.762,.028,.114,.278,.621,-.196,-.553,.559,.548,-.13,.478,-.604,-.507,-.349,-.483,.699,-.151,.5,.562,.183,-.255,.752,.241,-.452,-.559,-.836,.376,-.642,-.839,-.109,.84,-.437,-.297,.72,-.652,-.097,.764,.3,.681,-.407,-.291,-.412,-.512,.457,-.69,-.315,-.101,.625,.451,.017,-.681,.103,-.51,.21,-.823,-.548,.025,.615,.463,.721,.006,-.403,-.158,.347,.582,.248,.154,.62,.156,.885,-.051,-.696,-.278,-.311,-.625,-.423,-.474,-.057,-.915,-.119,.673,-.269,.281,-.628,-.254,.334,-.668,-.019,-.658,.473,.72,-.131,.468,.02,.517,.743,-.062,-.019,.684,.259,-.641,.458,.46,.336,-.084,-.83,-.564,.636,-.35,-.643,.155,-.648,.472,-.017,-.862,-.478,.56,.533,.089,.712,-.282,-.245,-.691,.089,-.407,.085,.725,.353,-.278,.005,.639,.442,-.761,-.016,.277,.74,.234,.621,-.283,.369,.067,.97,-.837,-.692,.116,-.385,.594,.507,-.734,.503,-.7,-.011,-.667,.313,-.44,-.192,.032,.662,.438,.753,-.35,-.578,.287,.295,.709,-.212,-.418,-.085,.862,-.418,.16,.899,-.3,-.614,-.442,.192,-.628,.448,-.331,.583,-.609,-.024,-.53,.578,-.636,.347,-.679,.342,.285,.545,.426,.539,.538,.13,.002,.46,.562,-.676,.272,.008,-.661,-.386,.057,-.102,-.674,.447,.259,-.493,.574,.525,-.134,.5,.477,-.739,-.136,.02,-.795,-.744,-.446,.74,-.362,.126,.9,-.75],mf={chisco:[[-.604,-.201,-.968],[-.649,.09,-.916],[-.669,-.056,-.781],[-.66,-.277,-.613],[-.596,-.47,-.619],[-.68,-.363,-.414],[-.74,-.242,-.278],[-.72,-.142,-.462],[-.7,.016,-.608],[-.702,.163,-.493],[-.723,.051,-.324],[-.752,-.072,-.151],[-.692,-.391,-.054],[-.563,-.615,-.398],[-.48,-.669,-.567],[-.43,-.591,-.933],[-.435,-.581,-1.009],[-.3,-.712,-1.107],[-.311,-.718,-.812],[-.412,-.74,-.555],[-.508,-.702,-.292],[-.554,-.665,-.158],[-.604,-.554,.09],[-.712,-.298,.069],[-.725,.124,.027],[-.714,.225,-.231],[-.683,.357,-.383],[-.681,.254,-.595],[-.537,.6,-.567],[-.607,.554,-.306],[-.676,.399,-.123],[-.686,.303,.057],[-.714,-.107,.2],[-.534,-.239,.509],[-.612,-.487,.225],[-.39,-.768,.155],[-.395,-.802,-.055],[-.23,-.891,-.248],[-.249,-.847,-.476],[-.287,-.8,-.602],[-.215,-.814,-.655],[-.172,-.791,-.776],[-.191,-.834,-.591],[-.172,-.9,-.31],[-.134,-.925,-.172],[-.211,-.895,-.041],[-.173,-.798,.287],[-.328,-.687,.376],[-.203,-.623,.526],[-.294,-.017,.666],[-.522,.208,.442],[-.314,.391,.528],[-.512,.561,.224],[-.452,.777,-.265],[-.284,.739,-.59],[.167,.807,-.512],[.071,.933,-.128],[.091,.664,.449],[-.023,.245,.668],[.007,-.009,.735],[.066,-.314,.721],[-.01,-.809,.309],[.029,-.924,.015],[.001,-.951,-.107],[.015,-.94,-.228],[0,-.917,-.37],[.01,-.826,-.723],[.192,-.799,-.731],[.192,-.844,-.583],[.236,-.91,-.269],[.135,-.945,-.184],[.284,-.882,-.002],[.192,-.786,.321],[.452,-.668,.319],[.298,-.54,.562],[.36,-.015,.633],[.597,.126,.392],[.359,.384,.498],[.546,.536,.191],[.518,.722,-.303],[.311,.754,-.547],[.566,.603,-.567],[.636,.516,-.307],[.671,.429,-.149],[.688,.267,.108],[.738,-.049,.156],[.582,-.236,.476],[.65,-.446,.247],[.462,-.729,.163],[.49,-.756,-.054],[.308,-.887,-.239],[.264,-.852,-.483],[.326,-.798,-.587],[.249,-.82,-.627],[.31,-.708,-1.085],[.33,-.722,-.8],[.455,-.724,-.559],[.543,-.691,-.289],[.601,-.646,-.171],[.635,-.556,.083],[.74,-.251,.043],[.747,.09,-.009],[.717,.223,-.162],[.685,.384,-.342],[.692,.324,-.581],[.713,.183,-.507],[.745,.065,-.34],[.766,-.111,-.094],[.708,-.433,-.086],[.595,-.601,-.396],[.527,-.626,-.575],[.491,-.534,-.894],[.455,-.572,-1.089],[.701,-.378,-.421],[.746,-.211,-.285],[.753,-.067,-.432],[.732,.038,-.612],[.643,-.154,-.934],[.652,.033,-.962],[.682,-.123,-.818],[.714,-.202,-.568],[.647,-.431,-.582]],karaone:[[-.284,.739,-.59],[.167,.807,-.512],[.311,.754,-.547],[-.452,.777,-.265],[.518,.722,-.303],[-.681,.254,-.595],[-.683,.357,-.383],[-.676,.399,-.123],[-.512,.561,.224],[.091,.664,.449],[.546,.536,.191],[.671,.429,-.149],[.685,.384,-.342],[.692,.324,-.581],[-.7,.016,-.608],[-.723,.051,-.324],[-.725,.124,.027],[-.522,.208,.442],[-.023,.245,.668],[.597,.126,.392],[.747,.09,-.009],[.745,.065,-.34],[.732,.038,-.612],[-.66,-.277,-.613],[-.74,-.242,-.278],[-.712,-.298,.069],[-.534,-.239,.509],[.066,-.314,.721],[.582,-.236,.476],[.74,-.251,.043],[.746,-.211,-.285],[.714,-.202,-.568],[-.561,-.397,-.89],[-.596,-.47,-.619],[-.637,-.521,-.286],[-.604,-.554,.09],[-.328,-.687,.376],[.004,-.713,.459],[.452,-.668,.319],[.635,-.556,.083],[.687,-.466,-.292],[.647,-.431,-.582],[.568,-.41,-.899],[-.48,-.669,-.567],[-.508,-.702,-.292],[-.395,-.802,-.055],[-.26,-.843,.103],[.015,-.858,.207],[.291,-.857,.103],[.49,-.756,-.054],[.543,-.691,-.289],[.527,-.626,-.575],[-.326,-.813,-.486],[-.317,-.83,-.416],[-.23,-.891,-.248],[.001,-.951,-.107],[.308,-.887,-.239],[.394,-.824,-.342],[.388,-.776,-.543],[-.287,-.8,-.602],[-.134,-.882,-.437],[0,-.917,-.37],[.259,-.873,-.411],[.326,-.798,-.587]],feis:[[-.452,.777,-.265],[-.681,.254,-.595],[-.676,.399,-.123],[-.723,.051,-.324],[-.66,-.277,-.613],[-.48,-.669,-.567],[-.134,-.882,-.437],[.259,-.873,-.411],[.527,-.626,-.575],[.714,-.202,-.568],[.745,.065,-.34],[.671,.429,-.149],[.692,.324,-.581],[.518,.722,-.303]],tol:[[.012,-.191,.741],[-.011,-.573,.596],[.057,-.741,.411],[.015,-.858,.207],[-.26,-.843,.103],[-.531,-.659,.051],[-.533,-.682,-.082],[-.447,-.757,-.28],[-.461,-.731,-.428],[-.412,-.74,-.555],[-.431,-.668,-.688],[-.383,-.648,-.906],[-.191,-.751,-.926],[-.234,-.786,-.719],[-.191,-.834,-.591],[-.192,-.884,-.381],[-.23,-.891,-.248],[-.351,-.838,-.114],[-.009,-.904,.084],[.001,-.951,-.107],[.015,-.94,-.228],[.053,-.905,-.425],[.039,-.857,-.575],[.01,-.826,-.723],[.038,-.792,-.862],[.229,-.742,-.914],[.268,-.789,-.697],[.269,-.831,-.554],[.259,-.873,-.411],[.236,-.91,-.269],[.332,-.863,-.064],[.337,-.839,.046],[.288,-.233,.678],[.462,-.527,.46],[.558,-.674,.034],[.575,-.67,-.103],[.48,-.761,-.258],[.456,-.758,-.404],[.455,-.724,-.559],[.445,-.657,-.709],[.415,-.623,-.876],[.565,-.505,-.704],[.609,-.509,-.559],[.629,-.549,-.379],[.63,-.583,-.21],[.695,-.307,-.573],[.716,-.327,-.376],[.727,-.349,-.215],[.708,-.433,-.086],[.708,-.389,.061],[.626,-.512,.215],[.592,-.081,.459],[.728,-.173,.184],[.738,-.128,.114],[.766,-.111,-.094],[.765,-.161,-.215],[.764,-.091,-.358],[.743,-.07,-.505],[.713,.183,-.507],[.735,.139,-.358],[.746,.087,-.206],[.727,.162,-.021],[.723,.113,.131],[.621,.207,.316],[.22,.021,.693],[.443,.167,.531],[.62,.376,.188],[.647,.481,-.023],[.686,.366,-.186],[.685,.384,-.342],[.683,.394,-.537],[.562,.614,-.486],[.596,.593,-.358],[.587,.607,-.193],[.47,.371,.422],[.439,.579,.301],[.501,.692,.025],[.412,.812,-.162],[.292,.824,-.409],[.311,.754,-.547],[.104,.853,-.54],[.083,.893,-.416],[.071,.933,-.128],[.023,.893,.109],[.023,.8,.312],[.121,.52,.545],[-.062,.303,.641],[-.389,.374,.488],[-.464,.6,.26],[-.477,.73,.008],[-.39,.815,-.126],[-.289,.805,-.437],[-.226,.766,-.533],[-.509,.638,-.504],[-.567,.637,-.354],[-.6,.576,-.153],[-.158,.072,.692],[-.425,.159,.547],[-.614,.366,.232],[-.666,.417,-.02],[-.683,.368,-.203],[-.683,.357,-.383],[-.672,.374,-.495],[-.702,.163,-.493],[-.713,.125,-.342],[-.734,.087,-.189],[-.729,.151,-.086],[-.725,.085,.1],[-.619,.138,.354],[-.578,-.137,.474],[-.302,-.257,.666],[-.348,-.635,.426],[-.612,-.487,.225],[-.685,-.107,.295],[-.733,-.161,.084],[-.742,-.162,-.076],[-.741,-.172,-.233],[-.741,-.083,-.345],[-.7,-.123,-.538],[-.66,-.335,-.558],[-.7,-.322,-.357],[-.711,-.347,-.204],[-.692,-.391,-.054],[-.675,-.424,.046],[-.602,-.588,-.275],[-.595,-.571,-.351],[-.562,-.537,-.608],[-.542,-.524,-.723]],eeg8:[[-.681,.254,-.595],[-.723,.051,-.324],[-.66,-.277,-.613],[-.712,-.298,.069],[-.637,-.521,-.286],[.745,.065,-.34],[.74,-.251,.043],[.066,-.314,.721]]},gf={scalp:pf,montages:mf},_f="http://www.w3.org/2000/svg",bi=()=>window.matchMedia("(prefers-reduced-motion: reduce)").matches;function Q(i,e={},t,n){const r=document.createElementNS(_f,i);for(const s in e)r.setAttribute(s,String(e[s]));return n!==void 0&&(r.textContent=n),t&&t.appendChild(r),r}function vf(i,e=document){const t=e.querySelector(i);if(!t)throw new Error(`missing element ${i}`);return t}const Za=()=>vf("#tip");function Ti(i,e){const t=Za();t.innerHTML=e,t.style.opacity="1";const n=t.offsetWidth,r=t.offsetHeight;let s=i.clientX+16,o=i.clientY-r-14;s+n>window.innerWidth-8&&(s=i.clientX-n-16),o<72&&(o=i.clientY+18),t.style.left=`${Math.max(8,s)}px`,t.style.top=`${o}px`}function Ai(){Za().style.opacity="0"}function is(i,e){i.addEventListener("pointermove",t=>Ti(t,typeof e=="string"?e:e())),i.addEventListener("pointerleave",Ai)}function vn(i,e,t=.3){if(!("IntersectionObserver"in window)){e();return}const n=new IntersectionObserver(r=>{for(const s of r)s.isIntersecting&&(n.disconnect(),e())},{threshold:t});n.observe(i)}const xf=i=>1-Math.pow(1-i,3);function rs(i,e,t,n,r){if(bi()||t<=0)return n(e),()=>{};let s=0;const o=performance.now(),a=l=>{const u=Math.min(1,(l-o)/t);n(i+(e-i)*xf(u)),u<1&&(s=requestAnimationFrame(a))};return s=requestAnimationFrame(a),()=>cancelAnimationFrame(s)}function ja(i,e,t,n,r=4){return r=Math.max(0,Math.min(r,t/2,n)),`M${i},${e+n}V${e+r}Q${i},${e} ${i+r},${e}H${i+t-r}Q${i+t},${e} ${i+t},${e+r}V${e+n}Z`}function Mf(i,e,t,n,r=4){return r=Math.max(0,Math.min(r,n/2,t)),`M${i},${e}H${i+t-r}Q${i+t},${e} ${i+t},${e+r}V${e+n-r}Q${i+t},${e+n} ${i+t-r},${e+n}H${i}Z`}const An=i=>i.toLocaleString("en-US");function Sf(i){let e=i>>>0;return()=>{e=e+1831565813>>>0;let t=e;return t=Math.imul(t^t>>>15,t|1),t^=t+Math.imul(t^t>>>7,t|61),((t^t>>>14)>>>0)/4294967296}}const Ja=gf,_i=[{key:"chisco",name:"Chisco",color:"#a283f2",channels:"122 EEG channels",detail:"Chinese sentences, read then imagined"},{key:"karaone",name:"KaraOne",color:"#f472b6",channels:"64 EEG channels",detail:"Phonemic prompts and words"},{key:"feis",name:"FEIS",color:"#2fd3bb",channels:"14 channels, consumer headset",detail:"English phonemes"},{key:"tol",name:"Thinking Out Loud",color:"#5aa2ff",channels:"128 EEG channels",detail:"Spanish direction words"}],Qa=(i,e,t)=>new F(i,t,e),fa=(()=>{const i=Ja.scalp,e=i.length/3,t=new Float32Array(e*3);for(let n=0;n<e;n++){const r=Qa(i[n*3],i[n*3+1],i[n*3+2]);t[n*3]=r.x,t[n*3+1]=r.y,t[n*3+2]=r.z}return t})(),Ef=`
  attribute float aRand;
  attribute vec3 aStart;
  uniform float uSize, uPR, uTime, uAssemble, uDissolve, uRef;
  varying float vAlpha;
  void main() {
    float t = clamp((uAssemble - aRand * 0.55) / 0.45, 0.0, 1.0);
    t = t * t * (3.0 - 2.0 * t);
    vec3 dir = normalize(position + vec3(1e-4));
    vec3 p = mix(aStart, position, t);
    p += dir * 0.006 * sin(uTime * 1.1 + aRand * 60.0);
    float dz = smoothstep(aRand * 0.7, aRand * 0.7 + 0.3, uDissolve);
    p += dir * dz * (0.15 + 0.35 * aRand);
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    gl_Position = projectionMatrix * mv;
    gl_PointSize = uSize * uPR * (uRef / -mv.z);
    vec3 nv = normalize(normalMatrix * dir);
    vAlpha = mix(0.22, 0.95, smoothstep(-0.35, 0.65, nv.z)) * t * (1.0 - dz);
  }`,yf=`
  uniform vec3 uColor;
  uniform float uOpacity;
  varying float vAlpha;
  void main() {
    float d = length(gl_PointCoord - 0.5);
    if (d > 0.5) discard;
    float a = smoothstep(0.5, 0.1, d);
    gl_FragColor = vec4(uColor, a * vAlpha * uOpacity);
  }`,bf=`
  attribute float aOrder;
  uniform float uSize, uPR, uReveal, uFade, uTime, uRef;
  varying float vAlpha;
  varying float vPop;
  void main() {
    float r = clamp((uReveal - aOrder * 0.65) / 0.35, 0.0, 1.0);
    float pop = r < 1.0 ? r * (1.0 + 0.6 * sin(r * 3.14159)) : 1.0;
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    gl_Position = projectionMatrix * mv;
    gl_PointSize = uSize * uPR * (uRef / -mv.z) * pop;
    vec3 nv = normalize(normalMatrix * normalize(position));
    vAlpha = mix(0.12, 1.0, smoothstep(-0.25, 0.5, nv.z)) * step(0.001, r) * (1.0 - uFade);
    vPop = 0.85 + 0.15 * sin(uTime * 2.0 + aOrder * 20.0);
  }`,Tf=`
  uniform vec3 uColor;
  varying float vAlpha;
  varying float vPop;
  void main() {
    float d = length(gl_PointCoord - 0.5);
    if (d > 0.5) discard;
    float core = smoothstep(0.2, 0.1, d);
    float halo = smoothstep(0.5, 0.18, d) * 0.28 * vPop;
    vec3 c = mix(uColor, vec3(1.0), core * 0.35);
    gl_FragColor = vec4(c, (core + halo) * vAlpha);
  }`;function eo(i,e,t,n,r){const s=new Cn,o=fa.length/3,a=new kt;a.setAttribute("position",new mt(fa,3));const l=new Float32Array(o),u=new Float32Array(o*3);for(let d=0;d<o;d++){l[d]=Math.random();const m=Math.random()*Math.PI*2,g=Math.acos(2*Math.random()-1),M=2.2+Math.random()*1.8;u[d*3]=M*Math.sin(g)*Math.cos(m),u[d*3+1]=M*Math.cos(g),u[d*3+2]=M*Math.sin(g)*Math.sin(m)}a.setAttribute("aRand",new mt(l,1)),a.setAttribute("aStart",new mt(u,3));const h=new Wt({vertexShader:Ef,fragmentShader:yf,transparent:!0,depthWrite:!1,blending:pi,uniforms:{uRef:{value:1},uSize:{value:n},uPR:{value:t},uTime:{value:0},uAssemble:{value:1},uDissolve:{value:0},uColor:{value:new ke("#b4c0d2")},uOpacity:{value:1}}});s.add(new ha(a,h));const f={};for(const d of i){const m=Ja.montages[d],g=new Float32Array(m.length*3),M=new Float32Array(m.length);m.forEach((I,R)=>{const A=Qa(I[0],I[1],I[2]);g[R*3]=A.x,g[R*3+1]=A.y,g[R*3+2]=A.z});const p=m.map(I=>I[1]),c=Math.min(...p),b=Math.max(...p);m.forEach((I,R)=>{M[R]=1-(I[1]-c)/(b-c+1e-6)});const y=new kt;y.setAttribute("position",new mt(g,3)),y.setAttribute("aOrder",new mt(M,1));const E=new Wt({vertexShader:bf,fragmentShader:Tf,transparent:!0,depthWrite:!1,blending:pi,uniforms:{uRef:{value:1},uSize:{value:r},uPR:{value:t},uReveal:{value:0},uFade:{value:0},uTime:{value:0},uColor:{value:new ke(e[d]||"#ffffff")}}});s.add(new ha(y,E)),f[d]=E}return{group:s,scalp:h,elec:f}}function to(i,e){i.scalp.uniforms.uRef.value=e;for(const t of Object.values(i.elec))t&&(t.uniforms.uRef.value=e)}function no(i){try{const e=new df({canvas:i,antialias:!1,alpha:!0,powerPreference:"low-power"});return e.setClearColor(0,0),e}catch{return null}}const io=(i,e=0,t=1)=>Math.min(t,Math.max(e,i)),e0=i=>(i=io(i),i*i*(3-2*i));function Yr(i,e,t,n,r=new F(0,.02,0)){const s=e*Math.PI/180,o=t*Math.PI/180;i.position.set(r.x+n*Math.sin(s)*Math.cos(o),r.y+n*Math.sin(o),r.z+n*Math.cos(s)*Math.cos(o)),i.lookAt(r)}function Af(){const i=document.getElementById("hero-canvas"),e=document.getElementById("hero-caption");if(!i)return;const t=no(i);if(!t){i.parentElement?.classList.add("no-gl");return}const n=Math.min(window.devicePixelRatio||1,2);t.setPixelRatio(n);const r=new Ka,s=new Tt(28,1,.1,50),o=Object.fromEntries(_i.map(y=>[y.key,y.color])),a=["tol","chisco","karaone","feis"],l=eo(a,o,n,2.5,12.5);to(l,5.4),r.add(l.group);const u=()=>{const y=i.getBoundingClientRect();t.setSize(y.width,y.height,!1),s.aspect=y.width/Math.max(1,y.height),s.updateProjectionMatrix()};u(),new ResizeObserver(u).observe(i);const h={x:0,y:0,tx:0,ty:0};window.addEventListener("pointermove",y=>{h.tx=y.clientX/window.innerWidth-.5,h.ty=y.clientY/window.innerHeight-.5});const f=2.2,d=3.6,m=1.2,g=.6,M=y=>{const E=_i.find(I=>I.key===y);return`${E.name} · ${E.channels}`};let p=-1;const c=(y,E)=>{e&&(e.classList.add("out"),window.setTimeout(()=>{e.textContent=y,e.style.color=E,e.classList.remove("out")},300))},b=y=>{l.scalp.uniforms.uTime.value=y,l.scalp.uniforms.uAssemble.value=e0(y/f)*1;const E=y-f*.8,I=E<0?-1:Math.floor(E/d),R=E-I*d;if(a.forEach((x,v)=>{const w=l.elec[x];w.uniforms.uTime.value=y;const H=I>=0&&I%a.length===v;w.uniforms.uReveal.value=H?e0(R/m):0,w.uniforms.uFade.value=H?e0((R-(d-g))/g):1}),I!==p&&I>=0){const x=a[I%a.length];c(M(x),o[x]),p=I}h.x+=(h.tx-h.x)*.04,h.y+=(h.ty-h.y)*.04;const A=-58+20*Math.sin(y*2*Math.PI/19)+h.x*14,C=9+4*Math.sin(y*2*Math.PI/23)-h.y*8;Yr(s,A,C,5.4),t.render(r,s)};if(bi()){l.scalp.uniforms.uAssemble.value=1,l.elec.tol.uniforms.uReveal.value=1,l.elec.tol.uniforms.uFade.value=0,a.slice(1).forEach(y=>l.elec[y].uniforms.uFade.value=1),e&&(e.textContent=M("tol"),e.style.color=o.tol),Yr(s,-58,9,5.4),t.render(r,s),new ResizeObserver(()=>t.render(r,s)).observe(i);return}ro(i,b)}function wf(){const i=document.getElementById("datasets-merge"),e=document.getElementById("row-canvas"),t=Array.from(document.querySelectorAll("#row-captions .rc")),n=document.getElementById("merge-after");if(!i||!e)return;const r=no(e);if(!r){i.classList.add("no-gl");return}const s=Math.min(window.devicePixelRatio||1,2);r.setPixelRatio(s);const o=new Ka,a=new Tt(24,1,.1,80),l=_i.map(b=>{const y=eo([b.key],{[b.key]:b.color},s,1.7,9);return o.add(y.group),y});let u=!1,h=1,f=1,d=10;const m=[],g=()=>{const b=e.getBoundingClientRect();h=b.width,f=b.height,r.setSize(h,f,!1),a.aspect=h/Math.max(1,f),u=h<720,m.length=0,u?[[-1.2,1.95],[1.2,1.95],[-1.2,-.85],[1.2,-.85]].forEach(([C,x])=>m.push(new F(C,x,0))):[-3.9,-1.3,1.3,3.9].forEach(C=>m.push(new F(C,.35,0)));const y=a.fov*Math.PI/180,E=u?5.2:10.6,I=u?7.6:3.4,R=E/2/(Math.tan(y/2)*a.aspect),A=I/2/Math.tan(y/2);d=Math.max(R,A),a.updateProjectionMatrix()};g(),new ResizeObserver(g).observe(e);const M=()=>{const b=i.getBoundingClientRect(),y=b.height-window.innerHeight;return io(-b.top/Math.max(1,y))},p=b=>{const y=b.clone().project(a);return{x:(y.x*.5+.5)*h,y:(-y.y*.5+.5)*f}};ro(e,b=>{const y=bi()?.3:M(),E=e0(y/.12),I=e0((y-.45)/.33);Yr(a,0,4,d,new F(0,.1,0)),l.forEach((R,A)=>{const C=m[A],x=new F(0,u?.55:.6,0);R.group.position.lerpVectors(C,x,I);const v=1+I*(u?.75:.45);R.group.scale.setScalar(v),to(R,d*v),R.group.rotation.y=(-.95+.25*Math.sin(b*.35+A*.8)+y*.6)*(1-I)+I*(-.75+.3*Math.sin(b*.3)),R.group.rotation.x=.12,R.scalp.uniforms.uTime.value=b,R.scalp.uniforms.uAssemble.value=E*(1+A*0),R.scalp.uniforms.uOpacity.value=A===3?1:1-I;const w=R.elec[_i[A].key];w.uniforms.uTime.value=b,w.uniforms.uReveal.value=e0((y-.06-A*.03)/.16),w.uniforms.uFade.value=I}),r.render(o,a),t.forEach((R,A)=>{const C=l[A].group.position.clone().add(new F(0,-1.05*l[A].group.scale.x,0)),x=p(C);R.style.transform=`translate(${x.x}px, ${x.y}px) translate(-50%, 0)`,R.style.opacity=String(E*(1-e0(I*2.2)))}),n&&(n.style.opacity=String(e0((y-.72)/.14))),n&&(n.style.transform=`translateY(${(1-e0((y-.72)/.14))*16}px)`)})}function ro(i,e){let t=0,n=!1,r=performance.now(),s=0,o=0;const a=f=>{e((f-r-s)/1e3),t=requestAnimationFrame(a)},l=()=>{n||(n=!0,o&&(s+=performance.now()-o),t=requestAnimationFrame(a))},u=()=>{n&&(n=!1,o=performance.now(),cancelAnimationFrame(t))};let h=!1;new IntersectionObserver(f=>{for(const d of f)h=d.isIntersecting,(h&&!document.hidden?l:u)()}).observe(i),document.addEventListener("visibilitychange",()=>document.hidden||!h?u():l()),e(0)}const Rf={"sub-01":{t:[-5.5,-5.48,-5.44,-5.4,-5.36,-5.32,-5.28,-5.24,-5.2,-5.16,-5.124,-5.084,-5.044,-5,-4.956,-4.92,-4.88,-4.84,-4.8,-4.76,-4.72,-4.68,-4.64,-4.6,-4.56,-4.52,-4.48,-4.44,-4.4,-4.36,-4.32,-4.28,-4.244,-4.204,-4.164,-4.124,-4.084,-4.044,-4,-3.96,-3.92,-3.88,-3.84,-3.8,-3.76,-3.72,-3.68,-3.64,-3.6,-3.56,-3.52,-3.48,-3.44,-3.4,-3.36,-3.32,-3.28,-3.24,-3.2,-3.16,-3.12,-3.08,-3.04,-3,-2.96,-2.92,-2.88,-2.84,-2.8,-2.76,-2.72,-2.68,-2.64,-2.6,-2.56,-2.52,-2.48,-2.44,-2.404,-2.364,-2.324,-2.284,-2.24,-2.2,-2.16,-2.12,-2.08,-2.04,-2,-1.96,-1.92,-1.88,-1.84,-1.8,-1.76,-1.72,-1.68,-1.64,-1.6,-1.56,-1.52,-1.48,-1.44,-1.4,-1.36,-1.32,-1.28,-1.24,-1.204,-1.164,-1.12,-1.08,-1.04,-1,-.964,-.924,-.88,-.84,-.8,-.76,-.72,-.68,-.64,-.6,-.56,-.52,-.48,-.44,-.4,-.36,-.32,-.28,-.24,-.2,-.16,-.12,-.08,-.04,0,.04,.08,.12,.16,.2,.24,.28,.32,.36,.4,.44,.48,.52,.56,.6,.64,.68,.72,.76,.8,.84,.88,.924,.964,1,1.04,1.08,1.12,1.164,1.204,1.24,1.28,1.32,1.36,1.4,1.44,1.48,1.52,1.56,1.6,1.64,1.68,1.72,1.76,1.8,1.84,1.88,1.92,1.96,2,2.04,2.08,2.12,2.16,2.2,2.24,2.284,2.324,2.364,2.404,2.44,2.48,2.52,2.56,2.6,2.64,2.68,2.72,2.76,2.8,2.84,2.88,2.92,2.96,3,3.04,3.08,3.12,3.16,3.2,3.24,3.28,3.32,3.36,3.4,3.44,3.48,3.52,3.56,3.6,3.64,3.68,3.72,3.76,3.8,3.84,3.88,3.92,3.96,4,4.044,4.084,4.124,4.164,4.204,4.244,4.28,4.32,4.36,4.4,4.44,4.48,4.52,4.56,4.6,4.64,4.68,4.72,4.76,4.8,4.84,4.88,4.92,4.956,5,5.044,5.084,5.124,5.16,5.2,5.24,5.28,5.32,5.36,5.4,5.44,5.48,5.52,5.56,5.6,5.64,5.68,5.72,5.76,5.8,5.84,5.88,5.92,5.96,6,6.04,6.08,6.12,6.16,6.2,6.24,6.28,6.32,6.36,6.4,6.44,6.48,6.52,6.56,6.6,6.64,6.68,6.72,6.76,6.8,6.84,6.88,6.92,6.96,7.004,7.044,7.08,7.12,7.16,7.2,7.24,7.28,7.32,7.36,7.4,7.44,7.48,7.52,7.56,7.6,7.64,7.68,7.72,7.76,7.8,7.84,7.88,7.92,7.96,8,8.04,8.08,8.12,8.16,8.2,8.24,8.28,8.32,8.36,8.4,8.44,8.476],v:[.0388,.0669,.0871,.0885,.087,.1085,.1569,.1499,.1363,.1371,.1124,.0839,.0783,.147,.2306,.3244,.5485,.6193,.6586,.5626,.4698,.2512,.4506,.5672,.5661,.6083,.4947,.4334,.2669,.1588,.2103,.2747,.3273,.3465,.341,.3148,.2535,.1763,.1387,.1403,.1431,.1279,.1381,.1653,.2023,.1914,.1467,.1135,.0965,.0937,.1029,.098,.1129,.1642,.1851,.1446,.1373,.1523,.1519,.1106,.1017,.105,.0906,.0889,.1052,.1235,.1214,.1168,.0994,.1096,.1102,.078,.0672,.0613,.052,.0913,.1395,.121,.1406,.1536,.1556,.1419,.1109,.0616,.099,.1355,.1427,.132,.1386,.1342,.0994,.0652,.0845,.0971,.1292,.1395,.1512,.1118,.085,.0589,.0565,.0628,.0709,.0847,.0899,.1238,.1397,.1425,.1318,.0938,.0877,.1168,.1223,.1476,.1541,.134,.0863,.0812,.1106,.1243,.1331,.1397,.1245,.0749,.0664,.0678,.0707,.085,.0719,.0543,.0841,.1019,.1017,.0957,.0886,.0795,.1053,.1298,.1342,.1822,.2197,.399,.6423,.4165,.375,.338,.2745,.2732,.3257,.1687,.1783,.1667,.1754,.1295,.1169,.1357,.1542,.1398,.1268,.1304,.1291,.1522,.0919,.1168,.1082,.1309,.114,.1052,.1247,.1314,.1263,.1172,.0866,.0582,.0774,.0854,.0985,.0911,.0684,.0484,.041,.0401,.0573,.0689,.0587,.0687,.0698,.0848,.0694,.0448,.0571,.0854,.0978,.1153,.0866,.0875,.1078,.1148,.141,.1641,.1429,.1065,.0707,.0728,.0866,.105,.1355,.1253,.1227,.1207,.1353,.1586,.1699,.1687,.1799,.1789,.1972,.1695,.1608,.2353,.2681,.3919,.4625,.6095,.8962,.934,1,.6149,.5802,.8649,.7979,.7483,.6792,.4554,.2907,.1692,.1698,.2163,.2531,.2783,.2859,.2833,.2695,.2795,.2504,.1719,.0942,.1311,.1461,.1296,.1293,.1155,.1012,.1189,.1279,.1184,.1118,.1252,.169,.1543,.1516,.1475,.1084,.0707,.0809,.1558,.2466,.3458,.579,.6212,.6461,.5796,.4427,.2491,.475,.5527,.5595,.5884,.4819,.4182,.2549,.1709,.2341,.2838,.3337,.3457,.333,.2953,.2265,.1588,.1472,.1564,.1412,.1222,.1433,.1733,.2044,.1891,.1458,.1313,.1142,.1143,.1138,.1105,.1233,.1739,.1917,.1626,.1574,.1704,.1722,.1294,.103,.099,.0904,.0993,.1214,.1534,.1502,.1284,.1047,.1108,.1139,.0769,.0626,.066,.0609,.1004,.1246,.1114,.139,.1485,.1519,.1307,.1084,.0675,.0892,.1154,.1287,.1161,.1172,.1283,.1038,.0724,.0791,.0811,.1123,.1368,.1626,.1133,.0722],n:6633},"sub-02":{t:[-5.5,-5.48,-5.44,-5.4,-5.36,-5.32,-5.28,-5.24,-5.2,-5.16,-5.124,-5.084,-5.044,-5,-4.956,-4.92,-4.88,-4.84,-4.8,-4.76,-4.72,-4.68,-4.64,-4.6,-4.56,-4.52,-4.48,-4.44,-4.4,-4.36,-4.32,-4.28,-4.244,-4.204,-4.164,-4.124,-4.084,-4.044,-4,-3.96,-3.92,-3.88,-3.84,-3.8,-3.76,-3.72,-3.68,-3.64,-3.6,-3.56,-3.52,-3.48,-3.44,-3.4,-3.36,-3.32,-3.28,-3.24,-3.2,-3.16,-3.12,-3.08,-3.04,-3,-2.96,-2.92,-2.88,-2.84,-2.8,-2.76,-2.72,-2.68,-2.64,-2.6,-2.56,-2.52,-2.48,-2.44,-2.404,-2.364,-2.324,-2.284,-2.24,-2.2,-2.16,-2.12,-2.08,-2.04,-2,-1.96,-1.92,-1.88,-1.84,-1.8,-1.76,-1.72,-1.68,-1.64,-1.6,-1.56,-1.52,-1.48,-1.44,-1.4,-1.36,-1.32,-1.28,-1.24,-1.204,-1.164,-1.12,-1.08,-1.04,-1,-.964,-.924,-.88,-.84,-.8,-.76,-.72,-.68,-.64,-.6,-.56,-.52,-.48,-.44,-.4,-.36,-.32,-.28,-.24,-.2,-.16,-.12,-.08,-.04,0,.04,.08,.12,.16,.2,.24,.28,.32,.36,.4,.44,.48,.52,.56,.6,.64,.68,.72,.76,.8,.84,.88,.924,.964,1,1.04,1.08,1.12,1.164,1.204,1.24,1.28,1.32,1.36,1.4,1.44,1.48,1.52,1.56,1.6,1.64,1.68,1.72,1.76,1.8,1.84,1.88,1.92,1.96,2,2.04,2.08,2.12,2.16,2.2,2.24,2.284,2.324,2.364,2.404,2.44,2.48,2.52,2.56,2.6,2.64,2.68,2.72,2.76,2.8,2.84,2.88,2.92,2.96,3,3.04,3.08,3.12,3.16,3.2,3.24,3.28,3.32,3.36,3.4,3.44,3.48,3.52,3.56,3.6,3.64,3.68,3.72,3.76,3.8,3.84,3.88,3.92,3.96,4,4.044,4.084,4.124,4.164,4.204,4.244,4.28,4.32,4.36,4.4,4.44,4.48,4.52,4.56,4.6,4.64,4.68,4.72,4.76,4.8,4.84,4.88,4.92,4.956,5,5.044,5.084,5.124,5.16,5.2,5.24,5.28,5.32,5.36,5.4,5.44,5.48,5.52,5.56,5.6,5.64,5.68,5.72,5.76,5.8,5.84,5.88,5.92,5.96,6,6.04,6.08,6.12,6.16,6.2,6.24,6.28,6.32,6.36,6.4,6.44,6.48,6.52,6.56,6.6,6.64,6.68,6.72,6.76,6.8,6.84,6.88,6.92,6.96,7.004,7.044,7.08,7.12,7.16,7.2,7.24,7.28,7.32,7.36,7.4,7.44,7.48,7.52,7.56,7.6,7.64,7.68,7.72,7.76,7.8,7.84,7.88,7.92,7.96,8,8.04,8.08,8.12,8.16,8.2,8.24,8.28,8.32,8.36,8.4,8.44,8.476],v:[.0115,.022,.0334,.0348,.0393,.0391,.0345,.0364,.0392,.0455,.0437,.0305,.0252,.05,.0703,.0962,.135,.1943,.2215,.1719,.1956,.167,.1275,.1223,.1543,.1889,.1656,.1277,.0694,.0423,.0358,.0348,.0424,.053,.0568,.0498,.0524,.0619,.065,.0621,.0341,.0113,.0125,.0135,.0183,.0134,.025,.0288,.0269,.024,.0286,.0341,.0287,.0174,.0174,.0218,.0182,.0144,.011,.0318,.0318,.0164,.0199,.016,.0327,.0351,.0254,.0197,.0161,.0126,.0342,.0471,.0291,.031,.0524,.0289,.0462,.028,.0251,.0299,.0266,.0354,.028,.02,.0423,.0447,.0252,.024,.0252,.0156,.02,.0224,.0125,.0194,.0321,.0169,.0212,.0293,.0224,.02,.0199,.0132,.0141,.0157,.015,.0149,.0195,.0134,.0229,.043,.0244,.0174,.0206,.0144,.0081,.0174,.0273,.0375,.0434,.0364,.0186,.0222,.0339,.0328,.0344,.0462,.0608,.064,.0557,.0613,.0575,.0431,.0236,.0202,.0157,.0425,.0815,.1122,.1701,.2315,.3084,.3697,.4118,.3226,.3286,.9456,1,.6629,.2689,.1058,.2958,.421,.4322,.3711,.2615,.1509,.0603,.0663,.1375,.1657,.1412,.1106,.0703,.0305,.0233,.0514,.0576,.0425,.0338,.0216,.0146,.0137,.0212,.0184,.0183,.019,.0171,.0121,.0112,.0105,.0053,.0065,.0087,.0076,.009,.0067,.0072,.0088,.0105,.0103,.0144,.0124,.0123,.008,.0098,.0113,.0144,.0163,.0145,.0102,.0091,.0113,.0086,.0091,.0094,.0117,.0103,.0246,.0379,.0499,.0647,.067,.0649,.0595,.0581,.0524,.0348,.0144,.0434,.0873,.1312,.1953,.2682,.3393,.4092,.4419,.2019,.4354,.7225,.7366,.5334,.285,.1261,.0773,.2081,.2834,.2945,.2759,.2365,.1755,.1102,.0411,.0365,.0784,.0944,.0861,.0807,.0705,.058,.0418,.0306,.0285,.0206,.0274,.0368,.0364,.0368,.0356,.0307,.0312,.033,.0388,.0375,.0268,.0306,.0542,.0712,.1,.1394,.1979,.2195,.1706,.192,.1654,.1233,.1276,.1579,.1896,.161,.1204,.0646,.0413,.0363,.0335,.0427,.0518,.0533,.0496,.0581,.0671,.0675,.0626,.0329,.0103,.0124,.0138,.0177,.0151,.0262,.0246,.0259,.0235,.0326,.0375,.03,.0137,.0168,.019,.0163,.0109,.0153,.0368,.0352,.0167,.0223,.0143,.0306,.0327,.0232,.0169,.0137,.0203,.0456,.0456,.022,.0338,.0498,.0276,.0392,.0212,.0297,.0331,.0288,.0345,.026,.0212,.0436,.0458,.0264,.0224,.0234,.0163,.0224,.0204,.0172,.0181,.0219,.0143,.0235,.0252,.0157],n:5631},"sub-03":{t:[-5.5,-5.48,-5.44,-5.4,-5.36,-5.32,-5.28,-5.24,-5.2,-5.16,-5.124,-5.084,-5.044,-5,-4.956,-4.92,-4.88,-4.84,-4.8,-4.76,-4.72,-4.68,-4.64,-4.6,-4.56,-4.52,-4.48,-4.44,-4.4,-4.36,-4.32,-4.28,-4.244,-4.204,-4.164,-4.124,-4.084,-4.044,-4,-3.96,-3.92,-3.88,-3.84,-3.8,-3.76,-3.72,-3.68,-3.64,-3.6,-3.56,-3.52,-3.48,-3.44,-3.4,-3.36,-3.32,-3.28,-3.24,-3.2,-3.16,-3.12,-3.08,-3.04,-3,-2.96,-2.92,-2.88,-2.84,-2.8,-2.76,-2.72,-2.68,-2.64,-2.6,-2.56,-2.52,-2.48,-2.44,-2.404,-2.364,-2.324,-2.284,-2.24,-2.2,-2.16,-2.12,-2.08,-2.04,-2,-1.96,-1.92,-1.88,-1.84,-1.8,-1.76,-1.72,-1.68,-1.64,-1.6,-1.56,-1.52,-1.48,-1.44,-1.4,-1.36,-1.32,-1.28,-1.24,-1.204,-1.164,-1.12,-1.08,-1.04,-1,-.964,-.924,-.88,-.84,-.8,-.76,-.72,-.68,-.64,-.6,-.56,-.52,-.48,-.44,-.4,-.36,-.32,-.28,-.24,-.2,-.16,-.12,-.08,-.04,0,.04,.08,.12,.16,.2,.24,.28,.32,.36,.4,.44,.48,.52,.56,.6,.64,.68,.72,.76,.8,.84,.88,.924,.964,1,1.04,1.08,1.12,1.164,1.204,1.24,1.28,1.32,1.36,1.4,1.44,1.48,1.52,1.56,1.6,1.64,1.68,1.72,1.76,1.8,1.84,1.88,1.92,1.96,2,2.04,2.08,2.12,2.16,2.2,2.24,2.284,2.324,2.364,2.404,2.44,2.48,2.52,2.56,2.6,2.64,2.68,2.72,2.76,2.8,2.84,2.88,2.92,2.96,3,3.04,3.08,3.12,3.16,3.2,3.24,3.28,3.32,3.36,3.4,3.44,3.48,3.52,3.56,3.6,3.64,3.68,3.72,3.76,3.8,3.84,3.88,3.92,3.96,4,4.044,4.084,4.124,4.164,4.204,4.244,4.28,4.32,4.36,4.4,4.44,4.48,4.52,4.56,4.6,4.64,4.68,4.72,4.76,4.8,4.84,4.88,4.92,4.956,5,5.044,5.084,5.124,5.16,5.2,5.24,5.28,5.32,5.36,5.4,5.44,5.48,5.52,5.56,5.6,5.64,5.68,5.72,5.76,5.8,5.84,5.88,5.92,5.96,6,6.04,6.08,6.12,6.16,6.2,6.24,6.28,6.32,6.36,6.4,6.44,6.48,6.52,6.56,6.6,6.64,6.68,6.72,6.76,6.8,6.84,6.88,6.92,6.96,7.004,7.044,7.08,7.12,7.16,7.2,7.24,7.28,7.32,7.36,7.4,7.44,7.48,7.52,7.56,7.6,7.64,7.68,7.72,7.76,7.8,7.84,7.88,7.92,7.96,8,8.04,8.08,8.12,8.16,8.2,8.24,8.28,8.32,8.36,8.4,8.44,8.476],v:[.0085,.0112,.016,.0229,.0272,.0268,.0229,.022,.0222,.0247,.0242,.0253,.0246,.0314,.0486,.0668,.1194,.1282,.1194,.1076,.0855,.073,.1182,.1369,.1009,.0663,.0383,.0232,.027,.0338,.0417,.0355,.026,.0218,.0197,.0215,.0325,.0311,.0233,.0217,.0241,.0235,.0148,.0104,.0122,.0129,.0149,.0181,.0179,.0195,.0202,.0184,.0151,.011,.0135,.0179,.0201,.0233,.0218,.018,.0143,.01,.0135,.0157,.0132,.0131,.0125,.0127,.0122,.014,.0195,.023,.0216,.023,.0229,.018,.0153,.0314,.0312,.0255,.0191,.0135,.014,.0159,.0162,.0164,.0153,.016,.0148,.0169,.0173,.0166,.016,.0128,.0109,.0127,.0146,.0159,.0169,.0148,.011,.0184,.0252,.0278,.0262,.0169,.014,.0188,.0239,.0189,.0161,.0138,.0101,.0094,.0096,.0115,.0127,.0149,.0171,.0156,.0114,.008,.0076,.0115,.0176,.0174,.0173,.0162,.0102,.0087,.0129,.0155,.0159,.015,.0154,.0186,.0256,.0338,.0395,.0451,.0451,.0316,.1038,.1014,.0563,.046,.0637,.0433,.0459,.0368,.0368,.0256,.0251,.0374,.04,.041,.0335,.0186,.0108,.0104,.0137,.0224,.0288,.026,.0254,.0262,.022,.0203,.0124,.0112,.0145,.0189,.0225,.03,.0257,.0184,.0174,.0174,.0115,.0101,.017,.0209,.0235,.013,.0102,.0137,.0142,.0155,.0135,.0166,.0135,.0158,.0156,.0158,.016,.0141,.0123,.0139,.0226,.035,.0468,.0514,.0616,.0593,.0433,.0229,.0153,.0321,.0568,.0794,.1069,.1338,.1488,.1603,.1537,.1368,.1088,.0702,.0384,.0834,.173,.2721,.3904,.5281,.6458,.7362,.5811,.1933,.3981,.8388,1,.9619,.7722,.5235,.256,.0702,.2356,.3835,.4589,.4688,.4361,.3736,.2892,.2056,.1099,.0359,.0579,.1131,.149,.1673,.171,.1612,.1374,.1112,.0855,.0617,.0449,.031,.0234,.0217,.0227,.0242,.0319,.0345,.0396,.0547,.0717,.0881,.1388,.1337,.1207,.109,.0797,.0837,.1281,.1445,.1048,.0708,.0448,.0286,.0269,.0366,.0433,.0347,.0256,.0233,.0223,.0253,.0358,.0322,.0244,.0223,.0244,.0231,.014,.0102,.0125,.0134,.0156,.0197,.0191,.0187,.0163,.0145,.0142,.0135,.0171,.0194,.02,.0232,.0225,.0183,.0151,.0123,.0164,.0178,.0146,.0149,.0135,.0132,.0122,.014,.0186,.0211,.0213,.023,.0232,.0184,.0159,.0316,.03,.0249,.0188,.0139,.0149,.0177,.0175,.0159,.0141,.0166,.0159,.017,.0148,.0121,.0121,.009,.0071,.01,.0108,.0088,.0062],n:6681}},pa=Rf,Cf=720,vi=-5.6,$r=8.6,Nt=70,D0=706,Ve=i=>Nt+(i-vi)/($r-vi)*(D0-Nt),_0=46,nn=128,rn=36,v0=200,Ft=340,Pf=i=>Ft-i*(Ft-v0);function Lf(){const i=document.getElementById("timeline");if(!i)return;const e=Q("defs",{},i),t=Q("pattern",{id:"hatch",width:7,height:7,patternUnits:"userSpaceOnUse",patternTransform:"rotate(45)"},e);Q("rect",{width:7,height:7,fill:"rgba(231,102,36,0.10)"},t),Q("line",{x1:0,y1:0,x2:0,y2:7,stroke:"rgba(231,102,36,0.55)","stroke-width":2.2},t);const n=Q("g",{},i);for(let C=-5;C<=8;C++)Q("line",{x1:Ve(C),x2:Ve(C),y1:360,y2:365,class:"base"},n),C%1===0&&Q("text",{x:Ve(C),y:381,"text-anchor":"middle",class:"t-small"},n,C===0?"0":`${C>0?"+":"−"}${Math.abs(C)}`);Q("line",{x1:Nt,x2:D0,y1:360,y2:360,class:"base"},n),Q("text",{x:D0,y:397,"text-anchor":"end",class:"t-small"},n,"seconds from the recorded trigger");const r=Q("g",{},i);Q("line",{x1:Ve(0),x2:Ve(0),y1:22,y2:360,stroke:"#fff","stroke-width":1.5},r),Q("rect",{x:Ve(0)-30,y:6,width:60,height:20,rx:10,fill:"#fff"},r),Q("text",{x:Ve(0),y:20,"text-anchor":"middle",style:"fill:#000;font-weight:600;font-size:11.5px"},r,"Trigger");const s=Q("g",{class:"layer"},i);Q("text",{x:Nt,y:_0-10,class:"t-soft t-small lbl"},s,"PUBLISHED DESCRIPTION  ·  trigger = sentence onset");const o=(C,x,v,w,H,B,X,K="t-ink")=>{const k=Q("rect",{x:Ve(x),y:w,width:Ve(v)-Ve(x),height:rn,rx:7,fill:H,stroke:B,"stroke-width":1.2,class:"lane-box"},C);return Q("text",{x:(Ve(x)+Ve(v))/2,y:w+rn/2+4.5,"text-anchor":"middle",class:K},C,X),k};o(s,0,5,_0,"rgba(51,140,237,0.16)","rgba(51,140,237,0.6)","Reading  0–5 s"),o(s,5,8.3,_0,"rgba(51,140,237,0.42)","#338ced","“Imagery”  5–8.3 s");const a=Q("g",{class:"layer"},i);Q("text",{x:Nt,y:nn-10,class:"t-soft t-small lbl"},a,"RELEASED STIMULUS PROGRAM  ·  trigger = sentence offset"),o(a,-5,0,nn,"rgba(255,255,255,0.10)","rgba(255,255,255,0.35)","Sentence on screen"),o(a,0,3.3,nn,"rgba(0,168,136,0.25)","#00a888","Recall"),o(a,3.3,5.08,nn,"rgba(255,255,255,0.05)","rgba(255,255,255,0.25)","Fixation","t-soft"),o(a,5.08,$r-.02,nn,"rgba(255,255,255,0.10)","rgba(255,255,255,0.35)","Next sentence");const l=Q("g",{class:"layer"},i);Q("rect",{x:Ve(5.08),y:_0-4,width:Ve(8.3)-Ve(5.08),height:nn+rn-_0+8,rx:9,fill:"url(#hatch)",stroke:"#e76624","stroke-width":1.5},l);const u=Q("g",{},l);Q("rect",{x:Ve(5.08)-6,y:_0+rn+8,width:Ve(8.3)-Ve(5.08)+12,height:34,rx:8,fill:"#0c0e12"},u),Q("text",{x:(Ve(5.08)+Ve(8.3))/2,y:_0+rn+22,"text-anchor":"middle",class:"t-ink t-small"},u,"3.2 s of the next sentence"),Q("text",{x:(Ve(5.08)+Ve(8.3))/2,y:_0+rn+36,"text-anchor":"middle",class:"t-small"},u,"inside “imagery”");const h=Q("g",{class:"layer"},i);Q("text",{x:Nt,y:v0-12,class:"t-soft t-small lbl"},h,"MEASURED VISUAL RESPONSES  ·  global field power, all trials averaged"),Q("line",{x1:Nt,x2:D0,y1:Ft,y2:Ft,class:"grid"},h);const f=[{t:-5,lab:"sentence on"},{t:3.3,lab:"fixation"},{t:5.08,lab:"next sentence"}];for(const C of f)Q("line",{x1:Ve(C.t),x2:Ve(C.t),y1:v0-2,y2:Ft,stroke:"rgba(255,255,255,0.35)","stroke-dasharray":"3 4"},h);Q("line",{x1:Ve(8.3),x2:Ve(8.3),y1:v0-2,y2:Ft,stroke:"#e76624","stroke-width":1.6,"stroke-dasharray":"1.5 4","stroke-linecap":"round"},h),Q("text",{x:Ve(8.3)-6,y:v0+14,"text-anchor":"end",class:"t-small",style:"fill:#f08a52"},h,"+8.3 s: expected if"),Q("text",{x:Ve(8.3)-6,y:v0+28,"text-anchor":"end",class:"t-small",style:"fill:#f08a52"},h,"trigger = onset"),Q("text",{x:Ve(3.3)+4,y:Ft+14,class:"t-small"},h,"+3.3");const d=Q("path",{fill:"rgba(0,168,136,0.12)"},h),m=Q("path",{fill:"none",stroke:"#2fd1ac","stroke-width":2,"stroke-linejoin":"round",class:"gfp-path"},h),g=Q("text",{x:D0,y:Ft+14,"text-anchor":"end",class:"t-small"},h),M=Q("rect",{x:Nt,y:v0,width:D0-Nt,height:Ft-v0,class:"hit"},h);let p="sub-01",c=!1;const b=()=>{const C=pa[p];let x="";C.t.forEach((w,H)=>{x+=`${H?"L":"M"}${Ve(w).toFixed(1)},${Pf(C.v[H]).toFixed(1)}`}),m.setAttribute("d",x),d.setAttribute("d",`${x}L${Ve(C.t[C.t.length-1]).toFixed(1)},${Ft}L${Ve(C.t[0]).toFixed(1)},${Ft}Z`),g.textContent=`${C.n.toLocaleString("en-US")} trials · ${p.replace("sub-0","S")}`;const v=m.getTotalLength();if(m.style.strokeDasharray=`${v}`,bi()){m.style.strokeDashoffset="0";return}m.style.transition="none",m.style.strokeDashoffset=`${v}`,m.getBoundingClientRect(),m.style.transition="",c&&requestAnimationFrame(()=>{m.style.strokeDashoffset="0"})};b(),M.addEventListener("pointermove",C=>{const x=i.getBoundingClientRect(),v=(C.clientX-x.left)/x.width*Cf,w=vi+(v-Nt)/(D0-Nt)*($r-vi),H=pa[p];let B=0;for(let X=0;X<H.t.length;X++)Math.abs(H.t[X]-w)<Math.abs(H.t[B]-w)&&(B=X);Ti(C,`<b>${H.t[B]>=0?"+":"−"}${Math.abs(H.t[B]).toFixed(2)} s</b>Field power ${(H.v[B]*100).toFixed(0)}% of this participant's peak`)}),M.addEventListener("pointerleave",Ai);const y=document.getElementById("tl-subject");y?.querySelectorAll("button").forEach(C=>{C.addEventListener("click",()=>{p=C.dataset.sub,y.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",String(x===C))),b()})});const E={l2:a,ov:l,gl:h},I=C=>{E.l2.style.opacity=C>=1?"1":"0",E.ov.style.opacity=C>=1?"1":"0",E.gl.style.opacity=C>=2?"1":"0",y.style.visibility=C>=2?"visible":"hidden",C>=2&&!c&&(c=!0,requestAnimationFrame(()=>{m.style.strokeDashoffset="0"}))};I(0);const R=Array.from(document.querySelectorAll("#scrolly .step")),A=new IntersectionObserver(C=>{for(const x of C)x.isIntersecting&&(R.forEach(v=>v.classList.toggle("active",v===x.target)),I(Number(x.target.dataset.step)))},{rootMargin:"-45% 0px -45% 0px"});R.forEach(C=>A.observe(C))}const Df=[{c:6,label:"价格和费用",s:"寄明信片到中国多少邮费"},{c:1,label:"个人行为和日常活动",s:"我想寄这张卡片"},{c:28,label:"衣物和服饰",s:"这新衣服怎么样"},{c:10,label:"健康和身体不适",s:"我太冲动了，没多想"},{c:20,label:"旅行和行李管理",s:"请出示您的驾照"},{c:31,label:"询问和个人事务",s:"您知道您开了多快吗"},{c:31,label:"询问和个人事务",s:"您超速了，您有喝酒吗"},{c:33,label:"道歉和请求原谅",s:"我只是没注意速度表"},{c:5,label:"人际交往和情感表达",s:"我在和朋友通电话"},{c:33,label:"道歉和请求原谅",s:"我得给你开张罚单"},{c:3,label:"交通和出行",s:"红灯不能右转"},{c:20,label:"旅行和行李管理",s:"请出示驾照和保险"},{c:3,label:"交通和出行",s:"交通拥堵可能耽误"},{c:9,label:"健康和安全建议",s:"慢慢开，不急"},{c:6,label:"价格和费用",s:"费用按距离计算"},{c:7,label:"住房和设施",s:"家具齐全的单身公寓"},{c:14,label:"家庭关系和家庭事件",s:"妈妈生病了，要照顾"},{c:7,label:"住房和设施",s:"房子出售，想了解详情"},{c:7,label:"住房和设施",s:"这间房间禁止吸烟"},{c:7,label:"住房和设施",s:"修理费从房租里扣除"},{c:31,label:"询问和个人事务",s:"你是我生命的救星"},{c:0,label:"个人信息",s:"她不在，请留言"},{c:0,label:"个人信息",s:"请她尽快回电"},{c:3,label:"交通和出行",s:"坐出租车会更好"},{c:36,label:"预订和旅行安排",s:"提供带浴室的双人房"},{c:9,label:"健康和安全建议",s:"请勿在此吸烟"},{c:1,label:"个人行为和日常活动",s:"我会找个吸烟位"},{c:18,label:"教育和学习",s:"课程内容太抽象"},{c:3,label:"交通和出行",s:"搭乘地铁去上课"},{c:3,label:"交通和出行",s:"地铁是最便宜的方式"},{c:9,label:"健康和安全建议",s:"早起的鸟儿有虫吃"},{c:13,label:"娱乐和媒体消费",s:"电影太精彩，不忍离开"},{c:9,label:"健康和安全建议",s:"早点儿休息，别熬夜"},{c:37,label:"饮食习惯",s:"早餐就在咖啡店解决"},{c:17,label:"提供和请求帮助",s:"迷路了，需要帮忙"},{c:3,label:"交通和出行",s:"直走右转到火车站"},{c:1,label:"个人行为和日常活动",s:"请送我到这个地址"},{c:34,label:"金融和付款",s:"对收费表示不满"},{c:4,label:"产品和质量保证",s:"商品损坏了，请求更换新的"},{c:3,label:"交通和出行",s:"寻找去酒店的路"},{c:28,label:"衣物和服饰",s:"买错了尺码，需要换货"},{c:24,label:"理发和美容护理",s:"理发时不要剪得太短"},{c:24,label:"理发和美容护理",s:"发型要求偏好中国风格"},{c:24,label:"理发和美容护理",s:"选择理发服务"},{c:6,label:"价格和费用",s:"我想询问邮资是多少"},{c:34,label:"金融和付款",s:"选择合适的保险金额"},{c:38,label:"饮食和用餐",s:"等待上菜，但时间很紧迫"},{c:38,label:"饮食和用餐",s:"点餐出错了，请求更换菜品"},{c:38,label:"饮食和用餐",s:"要打包剩下的菜"},{c:34,label:"金融和付款",s:"结账时发现账单有错误"},{c:20,label:"旅行和行李管理",s:"包被偷了，寻求帮助"},{c:0,label:"个人信息",s:"询问邮局的位置"},{c:21,label:"时间和日程安排",s:"询问现在的时间和日期。"},{c:38,label:"饮食和用餐",s:"选择喜欢的菜品"},{c:23,label:"求职和职业发展",s:"搬家独立生活了，需要找份工作"},{c:28,label:"衣物和服饰",s:"我想买这双鞋"},{c:33,label:"道歉和请求原谅",s:"我忘记了，我真傻"},{c:34,label:"金融和付款",s:"您想怎么付款"},{c:34,label:"金融和付款",s:"我有现金，让我看看"},{c:6,label:"价格和费用",s:"我们在哪里能省更多钱"},{c:38,label:"饮食和用餐",s:"我们可以多在家吃饭"},{c:21,label:"时间和日程安排",s:"我们可以提前退休"},{c:28,label:"衣物和服饰",s:"这件衣服太贵了"},{c:28,label:"衣物和服饰",s:"这件衣服很漂亮"},{c:31,label:"询问和个人事务",s:"你真的觉得它很漂亮吗"},{c:31,label:"询问和个人事务",s:"你自己开车吗"},{c:3,label:"交通和出行",s:"我刚买了新车，每天开车上班"},{c:9,label:"健康和安全建议",s:"新手开车要尽量小心"},{c:9,label:"健康和安全建议",s:"安全是最重要的"},{c:3,label:"交通和出行",s:"市中心的交通信号很烦人"},{c:3,label:"交通和出行",s:"我们现在已经出城了"},{c:9,label:"健康和安全建议",s:"说起来容易做起来难"},{c:3,label:"交通和出行",s:"我们要过拥堵的路段"},{c:3,label:"交通和出行",s:"路上有很多标志，比如注意儿童"},{c:17,label:"提供和请求帮助",s:"下午好，小姐，需要帮忙吗"},{c:28,label:"衣物和服饰",s:"我想买这件衣服"},{c:33,label:"道歉和请求原谅",s:"不好意思打扰您了"},{c:36,label:"预订和旅行安排",s:"请问皇家酒店在哪里"},{c:10,label:"健康和身体不适",s:"我有点迷路了"},{c:1,label:"个人行为和日常活动",s:"我忘了带眼镜"},{c:9,label:"健康和安全建议",s:"请您抬头挺胸"},{c:17,label:"提供和请求帮助",s:"我会尽力帮助您"},{c:3,label:"交通和出行",s:"沿着这条路走"},{c:3,label:"交通和出行",s:"酒店就在您右手边"},{c:3,label:"交通和出行",s:"酒店对面有邮局"},{c:3,label:"交通和出行",s:"酒店很容易找到"},{c:3,label:"交通和出行",s:"步行大约需要半小时"},{c:3,label:"交通和出行",s:"您可以乘坐出租车"},{c:17,label:"提供和请求帮助",s:"感谢您的帮助"},{c:16,label:"情感和人际关系",s:"那个人摔倒了"},{c:16,label:"情感和人际关系",s:"我们得看看他怎么样"},{c:35,label:"问候和情感状态",s:"您还好吗先生"},{c:9,label:"健康和安全建议",s:"快检查他的脉搏"},{c:16,label:"情感和人际关系",s:"他没有呼吸了"},{c:3,label:"交通和出行",s:"救护车正在来的路上"},{c:33,label:"道歉和请求原谅",s:"对不起先生，您不能停在这儿"},{c:1,label:"个人行为和日常活动",s:"我只是在等朋友"},{c:3,label:"交通和出行",s:"这里不允许停车"},{c:3,label:"交通和出行",s:"我没看到停车标志"},{c:31,label:"询问和个人事务",s:"您应该看到了标志"},{c:33,label:"道歉和请求原谅",s:"我不得不给您开罚单"},{c:4,label:"产品和质量保证",s:"您可以买个新手表"},{c:9,label:"健康和安全建议",s:"为什么要麻烦呢"},{c:31,label:"询问和个人事务",s:"先生请坐这儿"},{c:24,label:"理发和美容护理",s:"我想剪头发和刮胡子"},{c:24,label:"理发和美容护理",s:"您想想剪什么发型"},{c:1,label:"个人行为和日常活动",s:"真是太好了，我正要出门"},{c:3,label:"交通和出行",s:"我在路边等你"},{c:1,label:"个人行为和日常活动",s:"灵感来了，我要写报告"},{c:16,label:"情感和人际关系",s:"她很负责任，我完全信任她"},{c:28,label:"衣物和服饰",s:"这真糟糕，我讨厌买衣服"},{c:31,label:"询问和个人事务",s:"请快点离开这里"},{c:0,label:"个人信息",s:"谢谢您的来电，请稍等"},{c:7,label:"住房和设施",s:"我要回家放下这些家具"},{c:6,label:"价格和费用",s:"我们有特别促销活动"},{c:30,label:"设备故障和环境问题",s:"电脑可能感染了病毒"},{c:9,label:"健康和安全建议",s:"我建议你运行杀毒软件"},{c:7,label:"住房和设施",s:"我要彻底重新装修厨房"},{c:14,label:"家庭关系和家庭事件",s:"我昨晚在家照顾弟弟"},{c:25,label:"社交和聚会活动",s:"我想邀请你参加派对"},{c:7,label:"住房和设施",s:"我们搬新家了"},{c:17,label:"提供和请求帮助",s:"请问有什么可以帮您的"},{c:27,label:"节日和庆祝活动",s:"这款花束非常受欢迎"},{c:1,label:"个人行为和日常活动",s:"我需要更好的东西"},{c:1,label:"个人行为和日常活动",s:"我需要更大更好的东西"},{c:31,label:"询问和个人事务",s:"你到底做了什么"},{c:1,label:"个人行为和日常活动",s:"从我的店里出去"},{c:4,label:"产品和质量保证",s:"技术更新换代很快"},{c:4,label:"产品和质量保证",s:"这台电脑是最新型号"},{c:28,label:"衣物和服饰",s:"这件衣服真漂亮"},{c:6,label:"价格和费用",s:"价格有点超出我的预算"},{c:6,label:"价格和费用",s:"给我个更好的价格吧"},{c:6,label:"价格和费用",s:"这是独家设计，很划算"},{c:1,label:"个人行为和日常活动",s:"我想再逛逛其他店"},{c:6,label:"价格和费用",s:"我可以给你特别折扣"},{c:3,label:"交通和出行",s:"我们有各种车型可供选择"},{c:3,label:"交通和出行",s:"我想租个音响好的车"},{c:5,label:"人际交往和情感表达",s:"我和女朋友玩得很开心"},{c:34,label:"金融和付款",s:"我可能负担不起"},{c:6,label:"价格和费用",s:"我们的价格非常好"},{c:30,label:"设备故障和环境问题",s:"我的手机可能坏了"},{c:9,label:"健康和安全建议",s:"我们先报警再去医院"},{c:33,label:"道歉和请求原谅",s:"事故是你的错"},{c:1,label:"个人行为和日常活动",s:"我要去找电话"},{c:9,label:"健康和安全建议",s:"保险买了更安心"},{c:15,label:"工作和职场交流",s:"我们只有这家办公室"},{c:0,label:"个人信息",s:"我们得填完表格"},{c:30,label:"设备故障和环境问题",s:"我们被困在雪地里了"},{c:30,label:"设备故障和环境问题",s:"我们可能会被困好几天"},{c:30,label:"设备故障和环境问题",s:"我们需要节约汽油"}],Uf={trials:Df},U0=Uf.trials,Jt=U0.length,ma=i=>i.replace(/[&<>"]/g,e=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[e]);function If(){const i=document.getElementById("strip"),e=document.getElementById("strip-num"),t=document.getElementById("strip-txt"),n=document.getElementById("strip-sub"),r=document.getElementById("strip-mode");if(!i||!e||!t||!n||!r)return;const s=[];for(let c=0;c<Jt;c++){const b=document.createElement("div");b.className="cell",i.appendChild(b),s.push(b)}const o=[];for(let c=0;c<Jt-1;c++){const b=document.createElement("div");b.className="link",i.appendChild(b),o.push(b)}let a=U0.map((c,b)=>b),l="order",u=7,h=25,f=24,d=4;const m=()=>{const c=i.clientWidth;h=c>720?25:c>460?15:10,d=c>720?5:4,f=Math.floor((c-d*(h-1))/h);const b=Math.ceil(Jt/h);i.style.height=`${b*(f+d)-d}px`,M(!1)},g=c=>({x:c%h*(f+d),y:Math.floor(c/h)*(f+d)}),M=(c=!0)=>{i.dataset.mode=l;const b=new Array(Jt);a.forEach((x,v)=>{b[x]=v});const y=x=>x>=0&&x+1<Jt&&U0[b[x]].c===U0[b[x+1]].c;let E=0;for(let x=0;x<Jt-1;x++)y(x)&&E++;let I=0,R=0;for(let x=0;x<Jt;x++){const v=a[x],w=s[x],{x:H,y:B}=g(v);w.style.width=`${f}px`,w.style.height=`${f}px`,w.style.transform=`translate(${H}px, ${B}px)`;const X=y(v)||y(v-1),K=l==="split"&&v%5===1,k=K&&X;K&&R++,k&&I++,w.classList.toggle("run",l!=="split"&&X),w.classList.toggle("test",K),w.classList.toggle("hitn",k),w.dataset.slot=String(v)}for(let x=0;x<Jt-1;x++){const v=o[x],w=g(x),H=g(x+1),B=w.y===H.y;v.style.width=`${d+6}px`,v.style.transform=`translate(${w.x+f-3}px, ${w.y+f/2-1.5}px)`,v.classList.toggle("on",B&&y(x)&&l!=="split")}const A=Number(e.textContent)||0,C=l==="split"?I:E;c?rs(A,C,700,x=>{e.textContent=String(Math.round(x))}):e.textContent=String(C),l==="order"?(t.innerHTML="of 149 neighbouring pairs share a category in this block. Across all 45 blocks: <b>0.199</b>",n.textContent="Orange links join neighbouring sentences from the same category."):l==="shuffle"?(t.innerHTML="of 149 pairs after shuffling within the block. Expected across all blocks: <b>0.060</b>",n.textContent="The same 150 sentences, randomly reordered within the block. Click again to reshuffle."):(t.innerHTML=`of ${R} test trials sit next to a training trial with the same label`,n.textContent="Outlined: test trials. Orange: a neighbour in training shares the label, so copying a neighbour's label would be right.")},p=()=>{const c=Sf(u++),b=U0.map((y,E)=>E);for(let y=Jt-1;y>0;y--){const E=Math.floor(c()*(y+1));[b[y],b[E]]=[b[E],b[y]]}a=b};r.querySelectorAll("button").forEach(c=>{c.addEventListener("click",()=>{const b=c.dataset.mode;b==="shuffle"?p():a=U0.map((y,E)=>E),l=b,r.querySelectorAll("button").forEach(y=>y.setAttribute("aria-pressed",String(y===c))),M()})}),s.forEach((c,b)=>{c.addEventListener("pointermove",y=>{const E=U0[b];Ti(y,`<b>Sentence ${b+1} of 150 · category ${E.c+1} of 39</b><span class="zh" lang="zh">${ma(E.s)}</span><span lang="zh">${ma(E.label)}</span>`)}),c.addEventListener("pointerleave",Ai)}),new ResizeObserver(()=>m()).observe(i),m()}const s0={pub:"#338ced",clock:"#e76624",eeg:"#00a888",sensor:"#d28e05"};function Nf(){const i=document.getElementById("chart-chisco");if(!i)return;const e=720,t=320,n={l:48,r:96,t:22,b:40},r=t-n.t-n.b,s=e-n.l-n.r,o=22,a=g=>n.t+r-g/o*r;for(let g=0;g<=20;g+=5)Q("line",{x1:n.l,x2:e-n.r,y1:a(g),y2:a(g),class:g?"grid":"base"},i),Q("text",{x:n.l-10,y:a(g)+4,"text-anchor":"end"},i,`${g}%`);const l=[{name:"Published EEG decoder",c:s0.pub,v:[13.9,13.6,14],label:!0,note:"Reported by the dataset authors"},{name:"Trial position only, no EEG",c:s0.clock,v:[19.1,19.5,19.2],label:!0,note:"Its own shuffled null: 18.7–19.0%"},{name:"Our EEG pipeline",c:s0.eeg,v:[7.5,8.1,6.9],nulls:[7.6,7.3,6.6],label:!1,note:""}],u=["S1","S2","S3"],h=s/3,f=48,d=2,m=3*f+2*d;u.forEach((g,M)=>{const p=n.l+M*h+(h-m)/2;l.forEach((c,b)=>{const y=p+b*(f+d),E=c.v[M],I=Q("path",{d:ja(y,a(E),f,a(0)-a(E)),fill:c.c,class:"bar-grow"},i);I.style.transitionDelay=`${M*.12+b*.08}s`,c.label&&Q("text",{x:y+f/2,y:a(E)-8,"text-anchor":"middle",class:"t-ink fade-late"},i,`${E.toFixed(1)}%`);const R=Q("rect",{x:y-1,y:n.t,width:f+2,height:r,class:"hit"},i);let A=`<b>${g} · ${c.name}</b>${E.toFixed(1)}%`;c.nulls&&(A+=`<br>Circular-shift null: ${c.nulls[M].toFixed(1)}%`),c.note&&(A+=`<br>${c.note}`),is(R,A)}),Q("text",{x:n.l+M*h+h/2,y:t-14,"text-anchor":"middle",class:"t-soft"},i,`Participant ${g}`)}),Q("line",{x1:n.l,x2:e-n.r+6,y1:a(2.56),y2:a(2.56),class:"chance"},i),Q("text",{x:e-n.r+12,y:a(2.56)+4},i,"chance 2.56%"),vn(i,()=>i.classList.add("drawn"))}function Ff(){const i=document.getElementById("chart-lodo");if(!i)return;const e=720,t=220,n={l:48,r:96,t:14,b:40},r=t-n.t-n.b,s=e-n.l-n.r,o=22,a=d=>n.t+r-d/o*r;for(let d=0;d<=20;d+=5)Q("line",{x1:n.l,x2:e-n.r,y1:a(d),y2:a(d),class:d?"grid":"base"},i),Q("text",{x:n.l-10,y:a(d)+4,"text-anchor":"end"},i,`${d}%`);const l=Q("g",{class:"fade-late"},i);Q("rect",{x:n.l,y:a(14),width:s,height:a(13.6)-a(14),fill:"rgba(51,140,237,0.35)"},l),Q("line",{x1:n.l,x2:e-n.r+6,y1:a(13.8),y2:a(13.8),stroke:s0.pub,"stroke-width":1.2,"stroke-dasharray":"5 4"},l),Q("text",{x:e-n.r+12,y:a(13.8)-3},l,"published,"),Q("text",{x:e-n.r+12,y:a(13.8)+12},l,"authors' split");const u=[2.64,3,3.74],h=s/3,f=48;u.forEach((d,m)=>{const g=n.l+m*h+(h-f)/2,M=Q("path",{d:ja(g,a(d),f,a(0)-a(d),3),fill:s0.eeg,class:"bar-grow"},i);M.style.transitionDelay=`${m*.12}s`,Q("text",{x:g+f/2,y:a(d)-8,"text-anchor":"middle",class:"t-ink fade-late"},i,`${d.toFixed(2)}%`);const p=Q("rect",{x:g-8,y:n.t,width:f+16,height:r,class:"hit"},i);is(p,`<b>S${m+1} · leave one day out</b>${d.toFixed(2)}% category accuracy from the imagery window (chance 2.56%)`),Q("text",{x:n.l+m*h+h/2,y:t-14,"text-anchor":"middle",class:"t-soft"},i,`Participant S${m+1}`)}),Q("line",{x1:n.l,x2:e-n.r+6,y1:a(2.56),y2:a(2.56),class:"chance"},i),Q("text",{x:e-n.r+12,y:a(2.56)+4},i,"chance 2.56%"),vn(i,()=>i.classList.add("drawn"))}function Of(){const i=document.getElementById("split-diagram");if(!i)return;const e=(t,n,r)=>{const s=document.createElement("div");s.className="sd-box",s.innerHTML=`<p class="sd-title">${t}</p><p class="sd-sub">${n}</p>`;const o=document.createElement("div");o.className="sd-days";for(let a=0;a<5;a++){const l=document.createElement("div");l.className="sd-day",l.innerHTML=`<span>Day ${a+1}</span>`;const u=document.createElement("div");u.className="sd-row";for(let h=0;h<30;h++){const f=document.createElement("i");r(a,h)&&(f.className="te"),f.style.transitionDelay=`${(a*30+h)*4}ms`,u.appendChild(f)}l.appendChild(u),o.appendChild(l)}s.appendChild(o),i.appendChild(s)};e("Authors' split","Schematic. Every fifth trial is test (white). Each test trial is flanked by training trials.",(t,n)=>n%5===1),e("Leave one day out","Schematic. A whole day is test. No test trial has a neighbour in training.",t=>t===3),vn(i,()=>i.classList.add("drawn"))}function Bf(){const i=document.getElementById("chart-kara");if(!i)return;const e=720,t=250,n={l:200,r:70,t:8,b:34},r=e-n.l-n.r,s=.4,o=h=>n.l+h/s*r,a=[{name:"Timing alone",sub:"random split",v:.298,lo:.256,hi:.342,c:s0.clock},{name:"EEG",sub:"random split",v:.178,lo:.106,hi:.259,c:s0.eeg},{name:"Screen-colour channel",sub:"random split",v:.129,lo:.07,hi:.199,c:s0.sensor},{name:"EEG",sub:"within blocks",v:.001,lo:null,hi:.001,c:s0.eeg,upper:!0}];for(let h=0;h<=.4001;h+=.1)Q("line",{x1:o(h),x2:o(h),y1:n.t,y2:t-n.b,class:h?"grid":"base"},i),Q("text",{x:o(h),y:t-12,"text-anchor":"middle"},i,h.toFixed(1));const l=(t-n.t-n.b)/a.length,u=28;a.forEach((h,f)=>{const d=n.t+f*l+l/2,m=d-u/2;Q("text",{x:n.l-14,y:d-2,"text-anchor":"end",class:"t-ink"},i,h.name),Q("text",{x:n.l-14,y:d+14,"text-anchor":"end",class:"t-small"},i,h.sub);const g=Q("path",{d:Mf(o(0),m,Math.max(o(h.v)-o(0),2),u),fill:h.c,class:"hbar-grow"},i);if(g.style.transitionDelay=`${f*.1}s`,h.lo!==null){const p=Q("g",{class:"fade-late"},i);Q("line",{x1:o(h.lo),x2:o(h.hi),y1:d,y2:d,class:"ci"},p),Q("line",{x1:o(h.lo),x2:o(h.lo),y1:d-5,y2:d+5,class:"ci"},p),Q("line",{x1:o(h.hi),x2:o(h.hi),y1:d-5,y2:d+5,class:"ci"},p)}Q("text",{x:(h.lo!==null?o(h.hi):o(h.v))+10,y:d+4.5,class:"t-ink fade-late"},i,h.upper?"≤ 0.001":h.v.toFixed(3));const M=Q("rect",{x:0,y:n.t+f*l,width:e,height:l,class:"hit"},i);is(M,`<b>${h.name}, ${h.sub}</b>`+(h.upper?"Upper 95% confidence limit ≤ 0.001 bits/trial":`${h.v.toFixed(3)} bits/trial<br>95% CI ${h.lo.toFixed(3)}–${h.hi.toFixed(3)}`))}),vn(i,()=>i.classList.add("drawn"))}function zf(){const i=document.getElementById("matrix");if(!i)return;const e=["S","G","W","U","P","B"],t=[["Label determined by time (blocked design)","Thinking Out Loud; KaraOne","Condition from timing 0.91–0.98 bits; KaraOne prompt from timing 0.298 vs EEG 0.178","SP"],["Stimulus-channel leak","KaraOne","Colour-sensor channel decodes the prompt, 0.129 bits","P"],["Identical fixed trial order for everyone","FEIS; Chisco","FEIS 160/160 positions identical across 21 participants","SP"],["Temporal clustering plus interleaved split","Chisco","Position-only 19.1–19.5% vs published 13.6–14.0%","SPB"],["Trigger at sentence offset","Chisco","Fixation response at +3.3 s in 130/135 blocks","W"],["Cue-offset response inside the window","Thinking Out Loud","Offset response at 0.63/0.72 s","W"],["Training-prior artefact","FEIS; UGR-MINDVOICE","A flat predictor scores +0.014 to +0.050 bits","UB"],["Crop leakage (same trial in train and test)","Thinking Out Loud; FEIS","+0.011 and +0.022 bits","G"],["Muscle and high-frequency activity in overt speech","Thinking Out Loud; FEIS","High-frequency power ×2.78 in overt speech","P"],["Eye movements and mislabelled eye channels","Thinking Out Loud","Vertical EOG opposite to the description in 27/30 sessions","P"],["Failing mastoid channels inside the average reference","KaraOne","81–130 µV common mode; also fixed by re-referencing","P"]];let n=`<table><thead><tr><th>Hazard</th><th>Where</th>${e.map(r=>`<th class="c">${r}</th>`).join("")}</tr></thead><tbody>`;t.forEach(([r,s,o,a],l)=>{n+=`<tr><td class="h">${r}<span class="ev">${o}</span></td><td class="ds">${s}</td>`,e.forEach((u,h)=>{n+=`<td class="c">${a.includes(u)?`<span class="dot" style="transition-delay:${(l*6+h)*25}ms" role="img" aria-label="caught by ${u}"></span>`:""}</td>`}),n+="</tr>"}),i.innerHTML=n+"</tbody></table>",vn(i,()=>i.classList.add("drawn"),.15)}const pt=1/0,rr=[{name:"EEG-8",sub:"ds003626 noise",cells:{0:{fit:535,lo:61,hi:pt},25:{fit:1218,lo:110,hi:pt},50:{fit:5212,lo:272,hi:pt},100:{fit:pt,lo:4351,hi:pt}}},{name:"EEG-64",sub:"UGR-MINDVOICE noise",cells:{0:{fit:303,lo:20,hi:pt},25:{fit:767,lo:36,hi:pt},50:{fit:2496,lo:90,hi:pt},100:{fit:69619,lo:789,hi:pt}}},{name:"EEG-128",sub:"ds003626 noise",cells:{0:{fit:29,lo:6,hi:398,meas:31},25:{fit:61,lo:14,hi:2539,meas:55},50:{fit:194,lo:39,hi:31974,meas:94},100:{fit:1987,lo:300,hi:pt}}},{name:"OPM-128",sub:"modelled noise",cells:{0:{fit:35,lo:7,hi:272,meas:25,censored:!0},25:null,50:{fit:203,lo:18,hi:3069,meas:28},100:{fit:1621,lo:100,hi:87938,meas:210}}}];function Hf(){const i=document.getElementById("chart-sens"),e=document.getElementById("jitter");if(!i||!e)return;const t=720,n=300,r={l:150,r:40,t:34,b:40},s=.6,o=5,a=m=>r.l+(Math.log10(m)-s)/(o-s)*(t-r.l-r.r),l=t-r.r;Q("rect",{x:a(100),y:r.t-6,width:l-a(100),height:n-r.b-r.t+6,fill:"rgba(255,255,255,0.025)"},i),Q("line",{x1:a(100),x2:a(100),y1:r.t-6,y2:n-r.b,stroke:"rgba(255,255,255,0.25)","stroke-dasharray":"3 4"},i),Q("text",{x:a(100)-8,y:r.t-14,"text-anchor":"end",class:"t-small"},i,"measured (≤ 100 per class)"),Q("text",{x:a(100)+8,y:r.t-14,class:"t-small"},i,"extrapolated");for(const m of[10,100,1e3,1e4,1e5])Q("line",{x1:a(m),x2:a(m),y1:r.t,y2:n-r.b,class:"grid"},i),Q("text",{x:a(m),y:n-r.b+20,"text-anchor":"middle"},i,m>=1e3?`${m/1e3}k`:String(m));Q("text",{x:l,y:n-6,"text-anchor":"end",class:"t-small"},i,"training trials per class (log scale)");const u=(n-r.t-r.b)/rr.length,h=rr.map((m,g)=>{const M=r.t+g*u+u/2;Q("text",{x:r.l-16,y:M-2,"text-anchor":"end",class:"t-ink"},i,m.name),Q("text",{x:r.l-16,y:M+14,"text-anchor":"end",class:"t-small"},i,m.sub);const p=Q("g",{},i),c=Q("line",{y1:M,y2:M,stroke:"rgba(203,213,225,0.55)","stroke-width":2,"stroke-linecap":"round"},p),b=Q("path",{fill:"rgba(203,213,225,0.55)"},p),y=Q("circle",{cy:M,r:6.5,fill:"#0c0e12",stroke:"#2fd1ac","stroke-width":2},p),E=Q("circle",{cy:M,r:7,fill:"#00a888",stroke:"#0c0e12","stroke-width":2},p),I=Q("text",{y:M-13,"text-anchor":"middle",class:"t-ink"},p),R=Q("text",{x:r.l+8,y:M+4.5,class:"t-small"},p,"not simulated at this jitter"),A=Q("rect",{x:r.l,y:M-u/2,width:l-r.l,height:u,class:"hit"},p);return{cy:M,range:c,arrow:b,fitDot:y,measDot:E,lab:I,na:R,hit:A,cur:{fit:100,meas:100,lo:100,hi:100}}}),f=m=>m===pt?l:Math.min(l,a(Math.max(m,4))),d=(m,g)=>{rr.forEach((M,p)=>{const c=h[p],b=M.cells[m],y=(x,v)=>x.style.opacity=v?"1":"0";if(y(c.na,!b),[c.range,c.arrow,c.fitDot,c.measDot,c.lab].forEach(x=>y(x,!!b)),!b){c.hit.onpointermove=null;return}const E={fit:f(b.fit),meas:b.meas?f(b.meas):f(b.fit),lo:f(b.lo),hi:f(b.hi)},I={...c.cur},R=x=>{const v=H=>I[H]+(E[H]-I[H])*x;c.range.setAttribute("x1",String(v("lo"))),c.range.setAttribute("x2",String(v("hi"))),c.fitDot.setAttribute("cx",String(v("fit"))),c.measDot.setAttribute("cx",String(v("meas")));const w=b.meas?v("meas"):v("fit");c.lab.setAttribute("x",String(Math.min(w,l-30))),c.cur={fit:v("fit"),meas:v("meas"),lo:v("lo"),hi:v("hi")}};g?rs(0,1,700,R):R(1),c.measDot.style.opacity=b.meas?"1":"0",c.arrow.setAttribute("d",b.hi===pt?`M${l},${c.cy-5}L${l+9},${c.cy}L${l},${c.cy+5}Z`:"");const A=b.meas??b.fit;c.lab.textContent=A===pt?"unreachable":`${b.censored?"≤ ":""}${An(A)}`;const C=`${An(b.lo)}–${b.hi===pt?"unreachable":An(b.hi)}`;c.hit.onpointermove=x=>{const v=[`<b>${M.name}, ${m} ms jitter</b>`];b.meas&&v.push(`Measured: ${b.censored?"≤ ":""}${An(b.meas)} trials per class`),v.push(`Fitted model: ${b.fit===pt?"unreachable":An(b.fit)} (range ${C})`),Ti(x,v.join("<br>"))},c.hit.onpointerleave=Ai})};d(25,!1),e.querySelectorAll("button").forEach(m=>{m.addEventListener("click",()=>{e.querySelectorAll("button").forEach(g=>g.setAttribute("aria-pressed",String(g===m))),d(Number(m.dataset.j),!0)})})}function Gf(){const i=document.querySelectorAll(".reveal");if(!("IntersectionObserver"in window)){i.forEach(t=>t.classList.add("in"));return}const e=new IntersectionObserver(t=>{for(const n of t)n.isIntersecting&&(n.target.classList.add("in"),e.unobserve(n.target))},{threshold:.12,rootMargin:"0px 0px -6% 0px"});i.forEach(t=>e.observe(t))}function Vf(){document.querySelectorAll("[data-count]").forEach(i=>{const e=Number(i.dataset.count),t=Number(i.dataset.dec||0),n=i.closest(".tile")??i;i.textContent=0 .toFixed(t),vn(n,()=>rs(0,e,1400,r=>{i.textContent=r.toFixed(t)}),.5)})}function kf(){const i=Array.from(document.querySelectorAll('[role="tab"]')),e=t=>{i.forEach(n=>{const r=n===t;n.setAttribute("aria-selected",String(r)),n.tabIndex=r?0:-1;const s=document.getElementById(n.getAttribute("aria-controls")||"");s&&(s.hidden=!r)})};i.forEach((t,n)=>{t.addEventListener("click",()=>e(t)),t.addEventListener("keydown",r=>{if(r.key!=="ArrowRight"&&r.key!=="ArrowLeft")return;const s=i[(n+(r.key==="ArrowRight"?1:i.length-1))%i.length];e(s),s.focus()})})}function Wf(){document.querySelectorAll("button[data-table]").forEach(i=>{i.addEventListener("click",()=>{const e=document.getElementById(i.dataset.table||"");if(!e)return;const t=e.hidden;e.hidden=!t,i.setAttribute("aria-expanded",String(t)),i.textContent=t?"Hide table":"Show as table"})})}Gf();Vf();Af();wf();Lf();If();Nf();Ff();Of();Bf();zf();Hf();kf();Wf();
