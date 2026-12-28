set -eu
cd sae/weights
rev=2cec22c21a872d690838e33457062e8b1a1b9d3a
model=biohub/ESMC-600M-sae-layer27-k64-codebook16384
url=https://hf-mirror.com/$model/resolve/$rev
curl -fsSL --retry 1 --connect-timeout 12 --max-time 50 "$url/config.json" -o config.json
cat config.json; date
curl -fsSL --retry 2 --connect-timeout 15 --max-time 350 "$url/layer_27.safetensors" -o layer_27.part
mv layer_27.part layer_27.safetensors
sha256sum config.json layer_27.safetensors >sha256.txt
cat sha256.txt; date
