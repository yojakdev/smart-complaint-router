set -eu
mkdir -p -m 700 .cache
curl -fLsS --retry 2 -o .cache/source.parquet https://huggingface.co/datasets/BEE-spoke-data/consumer-finance-complaints/resolve/088cc7308d4afc2a880f2329d08e2f7a09188ec6/data/train-00000-of-00007.parquet
