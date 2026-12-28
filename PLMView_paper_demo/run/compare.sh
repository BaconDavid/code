set -eu
for i in $(seq 1 140); do
  if [ "$(ls anchors | wc -l)" = 203 ]; then break; fi
  if [ "$((i%10))" = 1 ]; then echo "embeddings $(ls embed | wc -l)"; fi
  sleep 4
done
[ "$(ls anchors | wc -l)" = 203 ]
cat > runner.py <<'PY'
import sys,os,torch
from mulan import LightAttModel, MulanConfig
def safe_load(path,device):
    ck=torch.load(path,map_location='cpu',weights_only=True)
    model=LightAttModel(MulanConfig(**ck["config"])).eval()
    model.load_state_dict(ck['state_dict'],strict=True)
    return model.to(device).eval()
LightAttModel.from_pretrained=staticmethod(safe_load)
if __name__=='__main__':
    import PLMV_compare as compare
    import PLMV_explain as explain
    tool=sys.argv.pop(1)
    print('modules:',compare.__file__,explain.__file__,flush=True)
    if tool=='compare': compare.main()
    elif tool=='explain': explain.main()
PY
python -u runner.py compare --anchors-dir anchors --sequences-dir embed --out-dir results/esm_comp --PLM facebook/esm2_t36_3B_UR50D --batch-size 1 --preload-device cuda --use-cuda True --verbose False > compare.log 2>&1 || { tail -30 compare.log; exit 1; }
tail -6 compare.log
python "$PLMBASE"/src/PLMV_tree_SCUT.py --repr-space results/esm_comp --out-dir results/esm_tree --seed 42 --verbose False
echo "ESM tree ready"

