from setuptools import setup,Extension
from Cython.Build import cythonize
import numpy
setup(ext_modules=cythonize([Extension("aligner.alignment_cython", ["src/aligner/alignment_cython.pyx"],include_dirs=[numpy.get_include()])]),package_dir={"":"src"},packages=["aligner"])
