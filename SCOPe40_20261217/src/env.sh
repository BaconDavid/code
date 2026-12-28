cd /mnt/yizhou/ai_coresets || exit 2
export E=$HOME/.local/share/mamba/envs
export HHLIB=$E/Shenzhen_GLM
export PATH=$E/Shenzhen_GLM/bin:$E/proteinclustertools/bin:$E/cctyper/bin:$PATH
export PY=$E/proteinclustertools/bin/python
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
