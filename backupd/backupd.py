#!/usr/bin/env python3
import os
import time
import shutil
import logging
import configparser
from datetime import datetime

CONFIG_PATH = "/home/dawuncel/backupd/backupd.conf"

def load_config():
    config = configparser.ConfigParser()
    config.read(CONFIG_PATH)
    return config["backup"]

def setup_logging(level):
    logging.basicConfig(
        level=getattr(logging, level),
        format="backupd: %(levelname)s %(message)s"
    )

def make_backup(cfg):
    source = cfg["source_dir"]
    backup_root = cfg["backup_dir"]

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    backup_path = os.path.join(backup_root, timestamp)

    logging.info(f"Создание резервной копии: {backup_path}")
    shutil.copytree(source, backup_path)

def cleanup_old_backups(cfg):
    keep = int(cfg["keep_last"])
    backups = sorted(os.listdir(cfg["backup_dir"]))

    while len(backups) > keep:
        old = backups.pop(0)
        shutil.rmtree(os.path.join(cfg["backup_dir"], old))
        logging.info(f"Удалена старая копия: {old}")

def main():
    cfg = load_config()
    setup_logging(cfg.get("log_level", "INFO"))
    interval = int(cfg["interval_minutes"]) * 60

    logging.info("Демон резервного копирования запущен")

    while True:
        try:
            make_backup(cfg)
            cleanup_old_backups(cfg)
        except Exception as e:
            logging.error(str(e))
        time.sleep(interval)

if __name__ == "__main__":
    main()

