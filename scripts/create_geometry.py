#!/usr/bin/env python3
"""
气溶胶采样模拟几何创建脚本
生成圆柱容器、采样管、送风口的几何文件
"""

import os
import sys
import math
import numpy as np

# 创建triSurface目录
os.makedirs('../constant/triSurface', exist_ok=True)

def create_cylinder_stl(filename, radius=0.5, height=1.0, resolution=100):
    """
    创建圆柱体STL文件
    """
    print(f"Creating cylinder: {filename}")
    
    # 生成圆柱体顶点
    vertices = []
    faces = []
    
    # 底部圆
    for i in range(resolution):
        angle = 2 * math.pi * i / resolution
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        vertices.append([x, y, 0.0])
    
    # 顶部圆
    for i in range(resolution):
        angle = 2 * math.pi * i / resolution
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        vertices.append([x, y, height])
    
    # 底部中心点
    vertices.append([0.0, 0.0, 0.0])
    # 顶部中心点
    vertices.append([0.0, 0.0, height])
    
    bottom_center = 2 * resolution
    top_center = 2 * resolution + 1
    
    # 创建侧面三角形
    for i in range(resolution):
        i_next = (i + 1) % resolution
        # 侧面由两个三角形组成
        faces.append([i, i_next, i + resolution])
        faces.append([i_next, i_next + resolution, i + resolution])
    
    # 创建底部三角形
    for i in range(resolution):
        i_next = (i + 1) % resolution
        faces.append([bottom_center, i_next, i])
    
    # 创建顶部三角形
    for i in range(resolution):
        i_next = (i + 1) % resolution
        faces.append([top_center, i + resolution, i_next + resolution])
    
    # 写入STL文件
    with open(filename, 'w') as f:
        f.write("solid cylinder\n")
        for face in faces:
            # 计算法向量
            v1 = np.array(vertices[face[1]]) - np.array(vertices[face[0]])
            v2 = np.array(vertices[face[2]]) - np.array(vertices[face[0]])
            normal = np.cross(v1, v2)
            normal = normal / np.linalg.norm(normal)
            
            f.write(f"  facet normal {normal[0]:.6e} {normal[1]:.6e} {normal[2]:.6e}\n")
            f.write("    outer loop\n")
            for vertex_idx in face:
                v = vertices[vertex_idx]
                f.write(f"      vertex {v[0]:.6e} {v[1]:.6e} {v[2]:.6e}\n")
            f.write("    endloop\n")
            f.write("  endfacet\n")
        f.write("endsolid cylinder\n")

def create_sampling_tube_stl(filename, radius=0.005, length=0.2, resolution=20):
    """
    创建采样管STL文件
    """
    print(f"Creating sampling tube: {filename}")
    
    vertices = []
    faces = []
    
    # 生成圆柱体顶点
    for i in range(resolution):
        angle = 2 * math.pi * i / resolution
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        vertices.append([x, y, 0.0])  # 管口
        vertices.append([x, y, length])  # 管底
    
    # 创建侧面三角形
    for i in range(resolution):
        i_next = (i + 1) % resolution
        # 侧面由两个三角形组成
        faces.append([2*i, 2*i_next, 2*i + 1])
        faces.append([2*i_next, 2*i_next + 1, 2*i + 1])
    
    # 写入STL文件
    with open(filename, 'w') as f:
        f.write("solid sampling_tube\n")
        for face in faces:
            # 计算法向量
            v1 = np.array(vertices[face[1]]) - np.array(vertices[face[0]])
            v2 = np.array(vertices[face[2]]) - np.array(vertices[face[0]])
            normal = np.cross(v1, v2)
            normal = normal / np.linalg.norm(normal)
            
            f.write(f"  facet normal {normal[0]:.6e} {normal[1]:.6e} {normal[2]:.6e}\n")
            f.write("    outer loop\n")
            for vertex_idx in face:
                v = vertices[vertex_idx]
                f.write(f"      vertex {v[0]:.6e} {v[1]:.6e} {v[2]:.6e}\n")
            f.write("    endloop\n")
            f.write("  endfacet\n")
        f.write("endsolid sampling_tube\n")

def create_inlet_stl(filename, radius=0.05, resolution=50):
    """
    创建送风口STL文件（圆盘）
    """
    print(f"Creating inlet: {filename}")
    
    vertices = []
    faces = []
    
    # 中心点
    vertices.append([0.0, 0.0, 0.0])
    
    # 圆周点
    for i in range(resolution):
        angle = 2 * math.pi * i / resolution
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        vertices.append([x, y, 0.0])
    
    # 创建三角形
    for i in range(resolution):
        i_next = (i + 1) % resolution
        faces.append([0, i_next + 1, i + 1])
    
    # 写入STL文件
    with open(filename, 'w') as f:
        f.write("solid inlet\n")
        for face in faces:
            # 法向量（垂直向上）
            f.write(f"  facet normal 0.000000e+00 0.000000e+00 1.000000e+00\n")
            f.write("    outer loop\n")
            for vertex_idx in face:
                v = vertices[vertex_idx]
                f.write(f"      vertex {v[0]:.6e} {v[1]:.6e} {v[2]:.6e}\n")
            f.write("    endloop\n")
            f.write("  endfacet\n")
        f.write("endsolid inlet\n")

# 创建几何文件
print("=== Creating Geometry Files ===")

# 1. 主容器
create_cylinder_stl('../constant/triSurface/main_cylinder.stl', 
                    radius=0.5, height=1.0, resolution=200)

# 2. 采样管（4个：2个水平，2个垂直）
# 水平采样管1
create_sampling_tube_stl('../constant/triSurface/sampling_tube_h1.stl', 
                          radius=0.005, length=0.2, resolution=30)

# 水平采样管2
create_sampling_tube_stl('../constant/triSurface/sampling_tube_h2.stl', 
                          radius=0.005, length=0.2, resolution=30)

# 垂直采样管1
create_sampling_tube_stl('../constant/triSurface/sampling_tube_v1.stl', 
                          radius=0.005, length=0.2, resolution=30)

# 垂直采样管2
create_sampling_tube_stl('../constant/triSurface/sampling_tube_v2.stl', 
                          radius=0.005, length=0.2, resolution=30)

# 3. 送风口和排风口
create_inlet_stl('../constant/triSurface/inlet.stl', radius=0.05, resolution=50)
create_inlet_stl('../constant/triSurface/outlet.stl', radius=0.05, resolution=50)

print("=== Geometry files created successfully ===")
