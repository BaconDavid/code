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
