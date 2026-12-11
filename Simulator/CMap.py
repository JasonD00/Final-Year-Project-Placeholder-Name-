# Loading and Inspecting data fro NASA CMAPSS
from pathlib import Path
import urllib.request
import zipfile
import pandas as pd

DATA_DIR = Path("data") # Data will fo here in this folder

# Download link for dataset
URL = ("https://phm-datasets.s3.amazonaws.com/NASA/"
       "6.+Turbofan+Engine+Degradation+Simulation+Data+Set.zip")

# Understanding the dataset:

# Unit 1: has 192 cycles - the last recorded cycle is the point if failure
# So RUL at cycle 1 etc
# Within the data set (train, test)

# train_FD001.txt
# -train: Full start to fail for all engines

# test_FD001.txt
# -test: when the engines stops, not fails
# For example unit 1, there is no cycle lifettime but it stops at 31
# but in RUL_FD001.txt the data shows (112) so after 31, there was 112 ccles left before failure
# so unit 1 last observed cycle (cycle 31) and had RUL or (112 cycles left)
# 31 + 112 = 143, unit 1s: so 143 cycle is the estimated point of failure

# Essentially which engine
# unit: exists as a integer ID for the rows of each engine.
# 100 engines in FD001

# The day in the engines lifecycle
# cycle: how long a particular unit lasted or current point of time

# op_setting1/2/3: The three operating conditions the engine was
# flying under that cycle

# s1 to s21: sensor channels, for degredation signals as engines wear out

INDEX_COLS = ["unit", "cycle"]
A_COLS = [f"op_settings{i}" for i in range(1, 4)]
B_COLS = [f"s{i}" for i in  range(1, 22)]
ALL_COLS = INDEX_COLS + A_COLS + B_COLS

# Download and Unpack the data, train_FD001.txt, test_FD001.txt, and RUL_FD001.txt
def download(data_dir: Path = DATA_DIR) -> None: # make folder if does not exist
    # check if exists, avoid redwonload 
    data_dir.mkdir(exist_ok=True) 
    if(data_dir / "train_FD001.txt").exists(): # if "data/train_FD001.txt" already exists
        return # stop and return
    # Download the outerzip, unpack, then delete the zip
    outer = data_dir / "outer.zip"
    print("Downloading CMAPSS...")
    urllib.request.urlretrieve(URL, outer) # download URL into data/outer.zip
    with zipfile.ZipFile(outer) as z: # unzip into data_dir
        z.extractall(data_dir) # delete data/outer.zip
    outer.unlink()
    # Find the inner zip "CMAPSSData.zip" and unpack
    for inner in data_dir.rglob("CMAPSSData.zip"):
        with zipfile.ZipFile(inner) as z:
            z.extractall(data_dir) # unzip into data_dir
    # Move all files into subfolder called "data/"
    for f in data_dir.rglob("*FD001.txt"): # for each file ending in "FD001"
        if f.parent != data_dir:
            f.replace(data_dir / f.name) # move into data_dir

# Load the training data 
def load_train(subset: str = "FD001", data_dir: Path = DATA_DIR) -> pd.DataFrame:
    # read txt, colums seperated by spaces, no header row
    df = pd.read_csv(data_dir / f"train_{subset}.txt", sep=r"\s+",
                     header=None, names=ALL_COLS)
    # for every row, find highest cycle number for that engine (unit as id)
    # transform max, and repeat engines life across all rows
    max_cycle = df.groupby("unit")["cycle"].transform("max")
    df["RUL"] = max_cycle - df["cycle"] # subtract current cycle from total lifetime to get failure
    return df

