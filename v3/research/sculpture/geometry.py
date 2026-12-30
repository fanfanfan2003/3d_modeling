"""Check near-field alignment at the three Fudi viewing positions.
u, v are pixel positions in the unmodified W (3568x2368), Q03/Q06 (960x637).
XYZ in m, origin at the spring centre, Z=0 the surrounding sidewalk datum.
"""
import numpy as np
from fudi_detail import CAMERAS
from fudi import SPRING

def camera(key):
    name={'W':'fudi_spring','Q03':'fudi_rims','Q06':'fudi_stone'}[key]
    width,height=(3568,2368) if key=='W' else (960,637)
    eye,target,f,*_=CAMERAS[name]
    eye=np.asarray(eye)
    z=np.subtract(target,eye)
    z/=np.linalg.norm(z)
    x=np.cross(z,[0,0,1])
    x/=np.linalg.norm(x)
    return eye-np.array([*SPRING[:2],0]),np.array([x,np.cross(z,x),z]),np.array([width,height])*.5,f*width/36

def project(key,p):
    eye,ax,c,f=camera(key)
    q=(np.asarray(p)-eye)@ax.T
    return c+f*q[...,:2]/q[...,2:3]

def unproject(key,uv,alt,axis=2):
    eye,ax,c,f=camera(key)
    ray=np.r_[(np.asarray(uv)-c)/f,1]@ax
    return eye+ray*((alt-eye[axis])/ray[axis])

def closest(**corresponding):
    normal=np.zeros((3,3))
    rhs=np.zeros(3)
    for key,uv in corresponding.items():
        eye,ax,c,f=camera(key)
        ray=np.r_[(np.asarray(uv)-c)/f,1]@ax
        P=np.eye(3)-np.outer(ray,ray)/np.dot(ray,ray)
        normal+=P
        rhs+=P@eye
    p=np.linalg.solve(normal,rhs)
    return p,{key:np.round(project(key,p)-uv,1) for key,uv in corresponding.items()}
