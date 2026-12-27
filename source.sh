set -eu
umask 077
mkdir -p .cache
curl -fsSL --retry 3 -o .cache/download.part https://files.consumerfinance.gov/f/documents/CCDB_Export_4_November_2022_through_August_2023.zip
mv .cache/download.part .cache/official.zip
