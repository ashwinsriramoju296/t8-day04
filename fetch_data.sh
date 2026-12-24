#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p data
curl -sSL -m 120 -o data/train_FD001.txt "https://raw.githubusercontent.com/cyrilli/TurboEngine_Dataset_NASA/master/CMAPSSData/train_FD001.txt"
curl -sSL -m 60 -o data/ori_pqal.json "https://raw.githubusercontent.com/pubmedqa/pubmedqa/master/data/ori_pqal.json"
curl -sSL -m 60 -o data/test_ground_truth.json "https://raw.githubusercontent.com/pubmedqa/pubmedqa/master/data/test_ground_truth.json"
curl -sL -m 60 -o data/telco.csv "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
echo "fetched"
