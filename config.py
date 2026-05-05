import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    # ── Security ──────────────────────────────────────────────────────────────
    SECRET_KEY = os.environ.get('SECRET_KEY', 'se-nao-gastar-o-desconto-eh-maior')

    # ── Database ──────────────────────────────────────────────────────────────
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{BASE_DIR / "instance" / "expenses.db"}'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── App settings ─────────────────────────────────────────────────────────
    MAX_USERS = 2           # raise this if you ever want more accounts
    CURRENCY_SYMBOL = '€'
    ITEMS_PER_PAGE = 20


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
