import vedo
import numpy as np

mesh = vedo.Mesh([np.random.rand(10, 3), np.random.randint(0, 10, (5, 3))])
print("points type:", type(mesh.points))
try:
    print("calling points():", mesh.points())
except Exception as e:
    print("error calling points():", e)
if hasattr(mesh, "vertices"):
    print("vertices type:", type(mesh.vertices))
