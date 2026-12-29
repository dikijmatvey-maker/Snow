import html
import json
import math
import os
import random
import threading
import time
from functools import wraps

import requests
import telebot
from telebot import types
from flask import Flask

TOKEN = os.environ.get("TOKEN")
if not TOKEN:
    raise SystemExit("Токен не найден. Добавь переменную TOKEN в Render.")

bot = telebot.TeleBot(TOKEN)

MASTER_ID = 5940161826

# ============================================================
# НАСТРОЙКИ
# ============================================================

GROUP_ID = -1002021366605
DATA_FILE = "snow_data.json"
RESTRICT_TO_GAME_CHAT = True

COLLECT_COOLDOWN = 10
ICE_COOLDOWN = 60
ICE_COOLDOWN_SHOVEL = 45
DEATH_TIME = 60
HP_MAX = 30
HP_REGEN_INTERVAL = 180
HP_REGEN_AMOUNT = 3
HP_REGEN_AMOUNT_HEATER = 5
MISS_CHANCE = 10

POISONS = {
    "yellow": {"ticks": 4, "interval": 15},
    "brown": {"ticks": 5, "interval": 12},
}

SNOW_LIMITS = {1: 10, 2: 20, 3: 30, 4: 50, 5: 75}
LIMIT_UPGRADE_COST = {2: 5, 3: 10, 4: 30, 5: 50}
LIMIT_UPGRADE_ICE = {5: 7}
COLLECTOR_COST = 30
SHOVEL_COST_SNOW = 75
SHOVEL_COST_ICE = 10
AUTO_COST = 20
AUTO_TICKS = 25
AUTO_INTERVAL = 180 / AUTO_TICKS
HEATER_COST_SNOW = 40
HEATER_COST_ICE = 5
CANNON_COST_SNOW = 70
CANNON_COST_ICE = 8
CANNON_MIN_AMMO = 3
CANNON_MAX_AMMO = 30
CANNON_FIRST_MIN = 3
TNT_COST_TRIT = 3
TNT_COST_SNOW = 20

MAX_SNOWBALLS = 10
MAX_TEA = 3
MAX_ICE = 10
MAX_TRIT = 3
GIVE_LIMIT = 10
GIVE_COOLDOWN = 60

TRIT_CHANCE = 3
KEEP_UPGRADES_ON_DEATH = False

SNOW = "❄️"
ICE = "🧊"
TRIT = "🧨"


def price(n):
    return f"{n}{SNOW}"


def price_ice(n):
    return f"{n}{ICE}"


# ============================================================
# НАЧАЛЬНЫЕ ДАННЫЕ (из snow_data.json)
# ============================================================

INITIAL_DATA = {
    "meta": {"last_regen": 1797954141.1012638},
    "players": {
        "5940161826": {
            "name": "𝐌𝐚𝐭𝐭",
            "username": "MattOverall",
            "hp": 30,
            "snow": 73,
            "snowballs": {"tnt": 2, "super": 6, "brown": 1, "yellow": 1},
            "items": {"tea": 3},
            "wall": {"type": "igloo", "name": "Иглу", "defense": 20, "max_defense": 20, "emoji": "🏔️"},
            "last_collect": 1797953343.8756585,
            "dead_until": 0,
            "last_regen": 1797674322.7787066,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "snow_level": 5,
            "collector": True,
            "auto_left": 0,
            "auto_next": 0,
            "stats": {
                "damage": 293,
                "damage_to": {
                    "6170286634": 5, "7989539134": 37, "6462049827": 21,
                    "7850548884": 4, "7527864291": 37, "2127334244": 11,
                    "6079901526": 49, "777000": 63, "8184420244": 5,
                    "8388349230": 17, "6813252598": 44
                },
                "snow": 2726,
                "kills": 3,
                "ice": 80,
                "trit": 15
            },
            "poison_type": None,
            "last_give": 1797952362.5044317,
            "give_total": 5,
            "poisons": [],
            "ice": 10,
            "trit": 3,
            "last_ice": 1797839558.5197518,
            "shovel": True,
            "heater": True,
            "cannon": True,
            "cannon_ammo": 30,
            "achievements": ["first_ice", "shovel", "super_throw", "tnt_wall", "igloo",
                             "snow_1000", "ice_30", "collector", "poison_kill", "first_kill"],
            "one_hp_until": 0
        },
        "7989539134": {
            "name": "save",
            "username": "save_vez_nan",
            "hp": 30,
            "snow": 19,
            "snowballs": {"super": 10},
            "items": {},
            "wall": None,
            "last_collect": 1797840026.386105,
            "dead_until": 0,
            "last_regen": 1797674322.7787194,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "snow_level": 5,
            "collector": True,
            "auto_left": 0,
            "auto_next": 0,
            "stats": {
                "damage": 329,
                "damage_to": {
                    "6170286634": 62, "6079901526": 11, "5940161826": 101,
                    "5534795093": 4, "7527864291": 54, "2127334244": 12,
                    "6177712484": 15, "6462049827": 40, "7850548884": 30
                },
                "snow": 1234,
                "kills": 10,
                "ice": 35,
                "trit": 7
            },
            "poison_type": None,
            "last_give": 1797789354.1758876,
            "give_total": 1,
            "poisons": [],
            "ice": 10,
            "trit": 3,
            "last_ice": 1797788922.455415,
            "shovel": True,
            "heater": False,
            "cannon": True,
            "cannon_ammo": 0,
            "achievements": ["first_ice", "shovel", "super_throw", "igloo",
                             "first_kill", "tnt_wall", "collector", "snow_1000", "ice_30"],
            "one_hp_until": 0
        },
        "8184420244": {
            "name": "Emperator Mark",
            "username": "Lim1boo",
            "hp": 30,
            "snow": 24,
            "snowballs": {"super": 9},
            "items": {"tea": 2},
            "wall": {"type": "igloo", "name": "Иглу", "defense": 18, "max_defense": 20, "emoji": "🏔️"},
            "last_collect": 1797777944.3739579,
            "dead_until": 0,
            "last_regen": 1797674322.7787263,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "snow_level": 3,
            "collector": True,
            "auto_left": 0,
            "auto_next": 0,
            "stats": {
                "damage": 121,
                "damage_to": {
                    "7527864291": 37, "2127334244": 9, "5417419984": 20,
                    "6776447545": 20, "6079901526": 15, "6177712484": 5,
                    "5940161826": 15
                },
                "snow": 339,
                "kills": 5,
                "ice": 0,
                "trit": 0
            },
            "poison_type": None,
            "last_give": 0,
            "give_total": 0,
            "poisons": [],
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": ["super_throw", "collector"],
            "one_hp_until": 0
        },
        "6170286634": {
            "name": "гуф",
            "username": "kinzuv",
            "hp": 30,
            "snow": 55,
            "snowballs": {"big": 3, "super": 2, "brown": 1, "medium": 2, "small": 1, "tnt": 1},
            "items": {"tea": 13},
            "wall": {"type": "igloo", "name": "Иглу", "defense": 5, "max_defense": 22, "emoji": "🏔️"},
            "last_collect": 1797953363.4935498,
            "dead_until": 0,
            "last_regen": 1797674382.7791088,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "snow_level": 5,
            "collector": True,
            "auto_left": 0,
            "auto_next": 0,
            "stats": {
                "damage": 109,
                "damage_to": {
                    "6079901526": 36, "7989539134": 25, "5940161826": 7,
                    "8184420244": 20, "7527864291": 4, "8388349230": 15,
                    "7850548884": 2
                },
                "snow": 470,
                "kills": 7,
                "ice": 9,
                "trit": 5
            },
            "poison_type": None,
            "last_give": 1797702740.0716698,
            "give_total": 5,
            "poisons": [],
            "ice": 2,
            "trit": 2,
            "last_ice": 1797856534.1312695,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": ["super_throw", "first_ice", "igloo", "collector"],
            "one_hp_until": 0
        },
        "6079901526": {
            "name": "𝐋𝐨𝐥𝐢",
            "username": "l0l1p0pa",
            "hp": 30,
            "snow": 40,
            "snowballs": {"super": 3},
            "items": {},
            "wall": {"type": "igloo", "name": "Иглу", "defense": 20, "max_defense": 20, "emoji": "🏔️"},
            "last_collect": 1797923751.1816857,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "snow_level": 5,
            "collector": True,
            "auto_left": 0,
            "auto_next": 0,
            "stats": {
                "damage": 140,
                "damage_to": {"6170286634": 26, "5940161826": 80, "6462049827": 19, "7850548884": 15},
                "snow": 707,
                "kills": 5,
                "ice": 35,
                "trit": 4
            },
            "poison_type": None,
            "last_give": 0,
            "give_total": 0,
            "poisons": [],
            "ice": 7,
            "trit": 2,
            "last_ice": 1797923550.951366,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": ["first_ice", "shovel", "super_throw", "ice_30", "igloo", "collector"],
            "one_hp_until": 0
        },
        "7309525220": {
            "name": "ᴜɴɪᴄʀᴀғᴛ zov",
            "username": "nyyvi",
            "hp": 30,
            "snow": 10,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 1797685253.2428513,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "snow_level": 1,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 3, "kills": 0, "ice": 0, "trit": 0},
            "poison_type": None,
            "last_give": 0,
            "give_total": 0,
            "poisons": [],
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": [],
            "one_hp_until": 0
        },
        "5534795093": {
            "name": "Vlad",
            "username": "Vianisimo",
            "hp": 30,
            "snow": 0,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 1797677278.1353636,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "snow_level": 1,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 6, "kills": 0, "ice": 0, "trit": 0},
            "poison_type": None,
            "last_give": 0,
            "give_total": 0,
            "poisons": [],
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": [],
            "one_hp_until": 0
        },
        "6462049827": {
            "name": "Milder",
            "username": "MilderFIM",
            "hp": 30,
            "snow": 0,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 0,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "snow_level": 1,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 0, "kills": 0, "ice": 0, "trit": 0},
            "poison_type": None,
            "last_give": 0,
            "give_total": 0,
            "poisons": [],
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": [],
            "one_hp_until": 0
        },
        "7850548884": {
            "name": "Napoleon | Goodboy | д-к Адам",
            "username": "Napoleon_6",
            "hp": 30,
            "snow": 8,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 1797799430.7693937,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 1797681779.2447507,
            "poison_by": None,
            "snow_level": 4,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "stats": {
                "damage": 33,
                "damage_to": {"6079901526": 13, "7989539134": 20},
                "snow": 365,
                "kills": 1,
                "ice": 18,
                "trit": 6
            },
            "poison_type": None,
            "last_give": 0,
            "give_total": 0,
            "poisons": [],
            "ice": 1,
            "trit": 1,
            "last_ice": 1797799191.4927578,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": ["collector", "first_ice", "igloo", "super_throw", "first_kill"],
            "one_hp_until": 0
        },
        "9038288898": {
            "name": "🄼🄰🄳🄸🄲🄽 FS | @observerw",
            "username": "Griffitik",
            "hp": 30,
            "snow": 3,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 1797705824.5737445,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "snow_level": 1,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 3, "kills": 0, "ice": 0, "trit": 0},
            "poison_type": None,
            "last_give": 0,
            "give_total": 0,
            "poisons": [],
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": [],
            "one_hp_until": 0
        },
        "7527864291": {
            "name": "Мᴀᴋᴄᴀᴩ",
            "username": "Nigtk",
            "hp": 30,
            "snow": 15,
            "snowballs": {},
            "items": {"tea": 1},
            "wall": None,
            "last_collect": 1797861227.7848563,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "poison_type": None,
            "snow_level": 5,
            "collector": True,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 1797685190.1763277,
            "give_total": 2,
            "stats": {
                "damage": 14,
                "damage_to": {"2127334244": 14},
                "snow": 273,
                "kills": 1,
                "ice": 11,
                "trit": 4
            },
            "poisons": [],
            "ice": 4,
            "trit": 3,
            "last_ice": 1797856001.6610487,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": ["first_ice", "collector", "super_throw"],
            "one_hp_until": 0
        },
        "2127334244": {
            "name": "𝐾𝑛𝑖𝑔ℎ𝑡 𝑁𝑖𝑔ℎ𝑡 𝑆𝑒𝑛𝑡𝑖𝑛𝑒𝑙",
            "username": "Tenshiars1",
            "hp": 30,
            "snow": 15,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 1797837852.7652965,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "poison_type": None,
            "snow_level": 3,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 78, "kills": 0, "ice": 0, "trit": 0},
            "poisons": [],
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": [],
            "one_hp_until": 0
        },
        "8392045308": {
            "name": "Ильюшкин",
            "username": None,
            "hp": 30,
            "snow": 5,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 1797800321.5253353,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "poison_type": None,
            "snow_level": 1,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 5, "kills": 0, "ice": 0, "trit": 0},
            "poisons": [],
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": [],
            "one_hp_until": 0
        },
        "7764934290": {
            "name": "❄Артём судья❄️#ZAS",
            "username": "ARTEMKASUDIA",
            "hp": 30,
            "snow": 62,
            "snowballs": {"super": 8},
            "items": {"tea": 5},
            "wall": {"type": "igloo", "name": "Иглу", "defense": 7, "max_defense": 20, "emoji": "🏔️"},
            "last_collect": 1797862847.5117173,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "poison_type": None,
            "snow_level": 5,
            "collector": True,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 1797711109.7531462,
            "give_total": 5,
            "stats": {
                "damage": 81,
                "damage_to": {"6079901526": 29, "777000": 22, "7850548884": 30},
                "snow": 484,
                "kills": 4,
                "ice": 30,
                "trit": 3
            },
            "poisons": [],
            "ice": 8,
            "trit": 3,
            "last_ice": 1797862855.4042795,
            "shovel": True,
            "heater": True,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": ["first_ice", "super_throw", "first_kill", "collector", "shovel", "ice_30"],
            "one_hp_until": 0
        },
        "5417419984": {
            "name": "Ananas",
            "username": "Ananas_Anananas",
            "hp": 30,
            "snow": 0,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 0,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "poison_type": None,
            "snow_level": 1,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 0, "kills": 0, "ice": 0, "trit": 0},
            "poisons": [],
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": [],
            "one_hp_until": 0
        },
        "6776447545": {
            "name": "Игрок",
            "username": None,
            "hp": 30,
            "snow": 0,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 0,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "poison_type": None,
            "snow_level": 1,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 0, "kills": 0, "ice": 0, "trit": 0},
            "poisons": [],
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": [],
            "one_hp_until": 0
        },
        "6177712484": {
            "name": "Амбоссодор Xiaomi",
            "username": "Vipper000",
            "hp": 30,
            "snow": 0,
            "snowballs": {"super": 3},
            "items": {},
            "wall": None,
            "last_collect": 1797862136.523103,
            "dead_until": 0,
            "poison_until": 0,
            "poison_last_tick": 0,
            "poison_by": None,
            "poison_type": None,
            "snow_level": 3,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "stats": {
                "damage": 20,
                "damage_to": {"8392045308": 19, "5940161826": 1},
                "snow": 50,
                "kills": 0,
                "ice": 0,
                "trit": 2
            },
            "poisons": [],
            "ice": 0,
            "trit": 2,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": ["super_throw"],
            "one_hp_until": 0
        },
        "777000": {
            "name": "Telegram",
            "username": None,
            "hp": 30,
            "snow": 0,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 0,
            "dead_until": 0,
            "poisons": [],
            "snow_level": 1,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 0, "kills": 0, "ice": 0, "trit": 0},
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": [],
            "one_hp_until": 0
        },
        "5159066282": {
            "name": "︎︎",
            "username": "Borriskjorn",
            "hp": 30,
            "snow": 0,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 0,
            "dead_until": 0,
            "poisons": [],
            "snow_level": 1,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 0, "kills": 0, "ice": 0, "trit": 0},
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": [],
            "one_hp_until": 0
        },
        "8319714474": {
            "name": "Miku",
            "username": "umogos",
            "hp": 30,
            "snow": 1,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 1797711502.0492396,
            "dead_until": 0,
            "poisons": [],
            "snow_level": 1,
            "collector": False,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 1, "kills": 0, "ice": 0, "trit": 0},
            "ice": 0,
            "trit": 0,
            "last_ice": 0,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "achievements": [],
            "one_hp_until": 0
        },
        "6264989490": {
            "name": "︎︎︎︎︎︎ ︎︎︎︎︎︎ Георгий",
            "username": "QwertyF4S",
            "hp": 30,
            "snow": 1,
            "ice": 0,
            "trit": 0,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 1797779528.3752685,
            "last_ice": 0,
            "dead_until": 0,
            "poisons": [],
            "snow_level": 1,
            "collector": False,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "achievements": [],
            "one_hp_until": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 1, "ice": 0, "kills": 0, "trit": 0}
        },
        "6740825103": {
            "name": "𝑠𝑜𝑣𝑦𝑢𝑠ℎ𝑎",
            "username": "sovyushaa",
            "hp": 30,
            "snow": 6,
            "ice": 1,
            "trit": 2,
            "snowballs": {"small": 5, "medium": 5},
            "items": {},
            "wall": None,
            "last_collect": 1797934284.5290337,
            "last_ice": 1797934266.6898465,
            "dead_until": 0,
            "poisons": [],
            "snow_level": 5,
            "collector": True,
            "shovel": True,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "achievements": ["collector", "shovel"],
            "one_hp_until": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 181, "ice": 18, "kills": 0, "trit": 2}
        },
        "8388349230": {
            "name": "˚₊‧꒰აL̅͟.͟L̅͟໒꒱𓃹`°",
            "username": "nanami_su",
            "hp": 30,
            "snow": 0,
            "ice": 0,
            "trit": 0,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 0,
            "last_ice": 0,
            "dead_until": 0,
            "poisons": [],
            "snow_level": 1,
            "collector": False,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "achievements": ["one_hp"],
            "one_hp_until": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 0, "ice": 0, "kills": 0, "trit": 0}
        },
        "6813252598": {
            "name": "михаил сухофрукт",
            "username": "bruh1356",
            "hp": 30,
            "snow": 0,
            "ice": 0,
            "trit": 0,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 0,
            "last_ice": 0,
            "dead_until": 0,
            "poisons": [],
            "snow_level": 1,
            "collector": False,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "achievements": [],
            "one_hp_until": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 0, "ice": 0, "kills": 0, "trit": 0}
        },
        "7459935250": {
            "name": "🥶🧊❄️𝐒𝐀𝐔𝐋_𝐆𝐎𝐎𝐃𝐌𝐀𝐍❄️🧊🥶",
            "username": "Soull_g0odman",
            "hp": 30,
            "snow": 20,
            "ice": 0,
            "trit": 0,
            "snowballs": {},
            "items": {},
            "wall": None,
            "last_collect": 1797799695.5450892,
            "last_ice": 0,
            "dead_until": 0,
            "poisons": [],
            "snow_level": 2,
            "collector": False,
            "shovel": False,
            "heater": False,
            "cannon": False,
            "cannon_ammo": 0,
            "auto_left": 0,
            "auto_next": 0,
            "last_give": 0,
            "give_total": 0,
            "achievements": [],
            "one_hp_until": 0,
            "stats": {"damage": 0, "damage_to": {}, "snow": 45, "ice": 0, "kills": 0, "trit": 0}
        }
    }
}


# ============================================================
# ДАННЫЕ
# ============================================================

LOCK = threading.RLock()


def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except Exception:
            return {}, {}
        if isinstance(raw, dict) and isinstance(raw.get("players"), dict):
            return raw["players"], raw.get("meta", {})
        if isinstance(raw, dict):
            return raw, {}
    # первый запуск — создаём из INITIAL_DATA
    players = INITIAL_DATA.get("players", {})
    meta = INITIAL_DATA.get("meta", {})
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "players": players}, f, ensure_ascii=False, indent=2)
    return players, meta


players, meta = load_data()


def save_data():
    with LOCK:
        tmp = DATA_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"meta": meta, "players": players}, f, ensure_ascii=False, indent=2)
        os.replace(tmp, DATA_FILE)


def sync(fn):
    @wraps(fn)
    def wrapper(*a, **kw):
        with LOCK:
            return fn(*a, **kw)
    return wrapper


def is_command(message):
    return bool(message.text) and message.text.strip().startswith("/")


def game(fn):
    @wraps(fn)
    def wrapper(message):
        if RESTRICT_TO_GAME_CHAT and message.chat.id != GROUP_ID:
            if is_command(message):
                try:
                    bot.reply_to(message, "❄️ Игра работает только в игровом чате.")
                except Exception:
                    pass
            return
        with LOCK:
            return fn(message)
    return wrapper


# ============================================================
# ПРЕДМЕТЫ
# ============================================================

SNOWBALLS = {
    "small": {"name": "Маленький снежок", "cost": 1, "damage": 1, "emoji": "⚪"},
    "medium": {"name": "Средний снежок", "cost": 3, "damage": 4, "emoji": "🔵"},
    "yellow": {"name": "Жёлтый снежок", "cost": 3, "damage": 1, "emoji": "🟡", "poison": "yellow"},
    "brown": {"name": "Коричневый снежок", "cost": 6, "damage": 2, "emoji": "💩", "poison": "brown"},
    "big": {"name": "Большой снежок", "cost": 5, "damage": 7, "emoji": "🔷"},
    "super": {"name": "Супер ком", "cost": 8, "damage": 12, "emoji": "💠"},
}

WALLS = {
    "small": {"name": "Маленький сугроб", "cost": 2, "defense": 1, "emoji": "❄️"},
    "medium": {"name": "Снежная стена", "cost": 5, "defense": 3, "emoji": "🧊"},
    "big": {"name": "Огромный снеговик", "cost": 10, "defense": 8, "emoji": "⛄"},
    "igloo": {"name": "Иглу", "cost": 20, "defense": 20, "emoji": "🏔️"},
}

SHOP_ITEMS = {
    "tea": {"name": "Тёплый чай", "cost": 3, "heal": 2, "emoji": "🍵"},
}


def sb_desc(sb):
    text = f"{sb['damage']} урон"
    if sb.get("poison") == "yellow":
        text += " + отравление (1 HP/15 сек)"
    elif sb.get("poison") == "brown":
        text += " + отравление (5 HP/12 сек, блок стены)"
    return text


# ============================================================
# ДОСТИЖЕНИЯ
# ============================================================

ACHIEVEMENTS = {
    "first_ice": {"name": "Первый лёд!", "desc": "Добудьте первый лёд."},
    "first_kill": {"name": "Первая кровь", "desc": "Убейте первого игрока."},
    "snow_1000": {"name": "Снежный король", "desc": "Добудьте 1000 снега."},
    "ice_30": {"name": "Ледяной лорд", "desc": "Добудьте 30 льда."},
    "igloo": {"name": "Строитель", "desc": "Постройте Иглу."},
    "max_limits": {"name": "Полный набор", "desc": "Имейте одновременно максимум всех лимитов."},
    "one_hp": {"name": "На волоске", "desc": "Выживите с 1 HP и не умрите минуту."},
    "collector": {"name": "Снегосборщик", "desc": "Купите снегосборщик."},
    "shovel": {"name": "Землекоп", "desc": "Купите лопату."},
    "cannon_kill": {"name": "Ответный залп", "desc": "Ваша снегопушка убила врага."},
    "tnt_wall": {"name": "Взрывотехник", "desc": "Взорвите чью-то стену взрывчаткой."},
    "super_throw": {"name": "Супер ком", "desc": "Киньте Супер ком."},
    "poison_kill": {"name": "Отравитель", "desc": "Убейте врага отравлением."},
}


def give_achievement(p, uid, code):
    if code not in ACHIEVEMENTS:
        return
    if code in p.get("achievements", []):
        return
    p.setdefault("achievements", []).append(code)
    ach = ACHIEVEMENTS[code]
    group_send(f"🏆 {pname(p)} получил ачивку \"{ach['name']}\"!\n{ach['desc']}")


def check_progress_achievements(p, uid):
    if p["stats"]["snow"] >= 1000:
        give_achievement(p, uid, "snow_1000")
    if p["stats"]["ice"] >= 30:
        give_achievement(p, uid, "ice_30")
    if p.get("collector"):
        give_achievement(p, uid, "collector")


# ============================================================
# ИГРОКИ
# ============================================================

def new_player():
    return {
        "name": None,
        "username": None,
        "hp": HP_MAX,
        "snow": 0,
        "ice": 0,
        "trit": 0,
        "snowballs": {},
        "items": {},
        "wall": None,
        "last_collect": 0,
        "last_ice": 0,
        "dead_until": 0,
        "poisons": [],
        "snow_level": 1,
        "collector": False,
        "shovel": False,
        "heater": False,
        "cannon": False,
        "cannon_ammo": 0,
        "auto_left": 0,
        "auto_next": 0,
        "last_give": 0,
        "give_total": 0,
        "achievements": [],
        "one_hp_until": 0,
        "stats": {"damage": 0, "damage_to": {}, "snow": 0, "ice": 0, "kills": 0, "trit": 0},
    }


def fix_player(p):
    for k, v in new_player().items():
        if k not in p:
            p[k] = v
    for k, v in (("damage", 0), ("damage_to", {}), ("snow", 0), ("ice", 0), ("kills", 0), ("trit", 0)):
        p["stats"].setdefault(k, v)
    if not isinstance(p.get("achievements"), list):
        p["achievements"] = []
    return p


def get_player(user_id):
    uid = str(user_id)
    if uid not in players:
        players[uid] = new_player()
    return fix_player(players[uid])


def set_name(p, user):
    p["name"] = user.first_name or "Игрок"
    p["username"] = user.username


def esc(s):
    return html.escape(str(s))


def pname(p):
    return esc(p.get("name") or "Игрок")


def fmt_secs(sec):
    sec = int(sec)
    if sec >= 60:
        m, r = divmod(sec, 60)
        return f"{m} мин. {r} сек." if r else f"{m} мин."
    return f"{sec} сек."


def is_dead(p):
    return time.time() < p.get("dead_until", 0)


def dead_left(p):
    return max(1, int(math.ceil(p["dead_until"] - time.time())))


def dead_text(p):
    return f"💀 Ты мёртв. Жди {fmt_secs(dead_left(p))} до возрождения."


def snow_limit(p):
    return SNOW_LIMITS.get(p["snow_level"], SNOW_LIMITS[1])


def snowball_total(p):
    return sum(c for c in p["snowballs"].values() if c > 0)


def add_snow(p, amount):
    room = max(0, snow_limit(p) - p["snow"])
    added = min(amount, room)
    p["snow"] += added
    p["stats"]["snow"] += added
    return added


def add_ice(p, amount):
    room = max(0, MAX_ICE - p["ice"])
    added = min(amount, room)
    p["ice"] += added
    p["stats"]["ice"] += added
    return added


def record_damage(attacker_uid, victim_uid, amount):
    if amount <= 0 or str(attacker_uid) == str(victim_uid):
        return
    a = get_player(attacker_uid)
    a["stats"]["damage"] += amount
    to = a["stats"]["damage_to"]
    to[str(victim_uid)] = to.get(str(victim_uid), 0) + amount


def add_poison(target, kind, by_uid):
    cfg = POISONS[kind]
    target["poisons"].append({
        "kind": kind,
        "left": cfg["ticks"],
        "next": time.time() + cfg["interval"],
        "by": str(by_uid),
    })


def poison_count(p, kind):
    return sum(1 for e in p["poisons"] if e["kind"] == kind and e["left"] > 0)


def has_brown_poison(p):
    return poison_count(p, "brown") > 0


def poison_seconds(p, kind):
    best = None
    now = time.time()
    for e in p["poisons"]:
        if e["kind"] == kind and e["left"] > 0:
            sec = max(0, e["next"] - now) + (e["left"] - 1) * POISONS[kind]["interval"]
            best = sec if best is None else max(best, sec)
    return 0 if best is None else int(best) + 1


def poison_lines(p):
    lines = []
    n = poison_count(p, "brown")
    if n:
        lines.append(f"💩 Отравление ×{n}: ещё {fmt_secs(poison_seconds(p, 'brown'))}, стену строить нельзя")
    n = poison_count(p, "yellow")
    if n:
        lines.append(f"☠️ Отравление ×{n}: ещё {fmt_secs(poison_seconds(p, 'yellow'))}")
    return lines


def die(p):
    p["hp"] = 0
    p["dead_until"] = time.time() + DEATH_TIME
    p["snow"] = 0
    p["ice"] = 0
    p["trit"] = 0
    p["snowballs"] = {}
    p["items"] = {}
    p["wall"] = None
    p["poisons"] = []
    p["auto_left"] = 0
    p["auto_next"] = 0
    p["cannon_ammo"] = 0
    p["one_hp_until"] = 0
    if not KEEP_UPGRADES_ON_DEATH:
        if p["shovel"]:
            p["shovel"] = False
            p["collector"] = True
        elif p["collector"]:
            p["collector"] = False
        if p["snow_level"] > 1:
            p["snow_level"] -= 1
        p["heater"] = False
        p["cannon"] = False


# ============================================================
# ИНТЕРФЕЙС
# ============================================================

def cb(action, arg, owner):
    return f"{action}:{arg}:{owner}"


def make_markup(buttons, per_row=2):
    markup = types.InlineKeyboardMarkup(row_width=per_row)
    if buttons:
        markup.add(*buttons)
    return markup


def btn(text, data):
    return types.InlineKeyboardButton(text, callback_data=data)


def reply(message, text, markup=None):
    return bot.reply_to(message, text, parse_mode="HTML", reply_markup=markup)


def send(chat_id, text):
    return bot.send_message(chat_id, text, parse_mode="HTML")


def group_send(text):
    try:
        bot.send_message(GROUP_ID, text, parse_mode="HTML")
    except Exception as e:
        print(f"[group] не удалось отправить: {e}")


def safe_delete(call):
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass


def answer(call, text=None, alert=False):
    try:
        bot.answer_callback_query(call.id, text, show_alert=alert)
    except Exception:
        pass


def guard(call):
    if RESTRICT_TO_GAME_CHAT and call.message.chat.id != GROUP_ID:
        answer(call, "Игра работает только в игровом чате.")
        return None
    try:
        _action, arg, owner = call.data.split(":", 2)
    except ValueError:
        answer(call)
        return None
    if str(call.from_user.id) != owner:
        answer(call, "❌ Это меню не для тебя.")
        return None
    p = get_player(call.from_user.id)
    set_name(p, call.from_user)
    return arg, p


def norm_text(m):
    if not m.text:
        return ""
    t = m.text.strip().lower()
    if t.startswith("."):
        t = t[1:].strip()
    return t


def word(*words):
    return lambda m: norm_text(m) in words


def starts(*words):
    def check(m):
        parts = norm_text(m).split()
        return bool(parts) and parts[0] in words
    return check


def args_of(message):
    t = (message.text or "").strip()
    if t.startswith("."):
        t = t[1:].strip()
    return t.split()[1:]


def args_look_like_command(args):
    return all(a.isdigit() or a.startswith("@") for a in args)


def find_target(message, args):
    rm = message.reply_to_message
    if rm is not None and rm.from_user is not None:
        u = rm.from_user
        if u.is_bot:
            return None, "❌ Нельзя выбрать бота."
        set_name(get_player(u.id), u)
        return u.id, None

    for ent in (getattr(message, "entities", None) or []):
        if ent.type == "text_mention" and getattr(ent, "user", None):
            u = ent.user
            if u.is_bot:
                return None, "❌ Нельзя выбрать бота."
            set_name(get_player(u.id), u)
            return u.id, None

    for tok in args:
        if tok.startswith("@"):
            uname = tok[1:].strip(".,!?;:").lower()
            if not uname:
                continue
            for uid, pl in players.items():
                if (pl.get("username") or "").lower() == uname:
                    return int(uid), None
            return None, (f"❌ Игрок @{esc(uname)} не найден. Пусть он напишет в чат любую команду "
                          f"(например «снег»), и бот его запомнит.")
    return None, None


# ============================================================
# СБОР СНЕГА
# ============================================================

@bot.message_handler(commands=['snow'])
@bot.message_handler(func=word("снег"))
@game
def cmd_snow(message):
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)

    if is_dead(p):
        reply(message, dead_text(p))
        return

    now = time.time()
    left = COLLECT_COOLDOWN - (now - p["last_collect"])
    if left > 0:
        reply(message, f"⏳ Жди ещё {int(left) + 1} сек.")
        return

    limit = snow_limit(p)
    if p["snow"] >= limit:
        reply(message, f"{SNOW} Лимит снега: {p['snow']}/{limit}. Потрать снег или улучши лимит в магазине.")
        return

    gain = 3 if p["shovel"] else 2 if p["collector"] else 1
    added = add_snow(p, gain)
    p["last_collect"] = now

    got_trit = False
    if random.randint(1, 100) <= TRIT_CHANCE and p["trit"] < MAX_TRIT:
        p["trit"] += 1
        p["stats"]["trit"] += 1
        got_trit = True

    save_data()
    check_progress_achievements(p, str(message.from_user.id))

    text = f"{SNOW} Собрано +{added} снега. В инвентаре: {p['snow']}/{limit}."
    if added < gain:
        text += " Лимит достигнут."
    if got_trit:
        text += f"\n{TRIT} Найден тратил! ({p['trit']}/{MAX_TRIT})"
    reply(message, text)


# ============================================================
# ДОБЫЧА ЛЬДА
# ============================================================

@bot.message_handler(commands=['ice'])
@bot.message_handler(func=word("лёд", "лед"))
@game
def cmd_ice(message):
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)

    if is_dead(p):
        reply(message, dead_text(p))
        return
    if p["snow_level"] < 4:
        reply(message, "❄️ Лёд открывается на 4 уровне лимита снега.")
        return
    if p["ice"] >= MAX_ICE:
        reply(message, f"{ICE} Лимит льда: {p['ice']}/{MAX_ICE}.")
        return

    now = time.time()
    cd = ICE_COOLDOWN_SHOVEL if p["shovel"] else ICE_COOLDOWN
    left = cd - (now - p["last_ice"])
    if left > 0:
        reply(message, f"⏳ Жди ещё {int(left) + 1} сек.")
        return

    added = add_ice(p, 1)
    p["last_ice"] = now
    save_data()
    check_progress_achievements(p, str(message.from_user.id))

    reply(message, f"{ICE} Добыто +{added} льда. В инвентаре: {p['ice']}/{MAX_ICE}.")


# ============================================================
# ЛЕПКА СНЕЖКОВ
# ============================================================

@bot.message_handler(commands=['craft'])
@bot.message_handler(func=word("лепить"))
@game
def cmd_craft(message):
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)

    if is_dead(p):
        reply(message, dead_text(p))
        return

    uid = message.from_user.id
    lines = [f"{SNOW} У тебя {p['snow']}/{snow_limit(p)} снега. "
             f"Снежков: {snowball_total(p)}/{MAX_SNOWBALLS}. Что слепить?\n"]
    buttons = []
    for key, sb in SNOWBALLS.items():
        lines.append(f"{sb['emoji']} {sb['name']}: {sb_desc(sb)}, цена {price(sb['cost'])}")
        buttons.append(btn(f"{sb['emoji']} {sb['name']} ({price(sb['cost'])})", cb("craft", key, uid)))
    reply(message, "\n".join(lines), make_markup(buttons))


@bot.callback_query_handler(func=lambda c: c.data.startswith("craft:"))
@sync
def craft_callback(call):
    g = guard(call)
    if not g:
        return
    key, p = g

    if is_dead(p):
        answer(call, dead_text(p))
        return

    sb = SNOWBALLS.get(key)
    if not sb:
        answer(call)
        return
    if p["snow"] < sb["cost"]:
        answer(call, f"❌ Не хватает снега. Нужно {price(sb['cost'])}.")
        return
    if snowball_total(p) >= MAX_SNOWBALLS:
        answer(call, f"❌ Лимит снежков: {MAX_SNOWBALLS}. Потрать снежки.", alert=True)
        return

    p["snow"] -= sb["cost"]
    p["snowballs"][key] = p["snowballs"].get(key, 0) + 1
    save_data()

    answer(call, f"✅ Слеплен {sb['name']}!")
    send(call.message.chat.id,
         f"✅ Ты слепил {sb['name']}!\n{SNOW} Осталось снега: {p['snow']}/{snow_limit(p)}\n"
         f"⚪ Снежков: {snowball_total(p)}/{MAX_SNOWBALLS}")


# ============================================================
# ИНВЕНТАРЬ
# ============================================================

def auto_seconds_left(p):
    if p["auto_left"] <= 0:
        return 0
    return int(max(0, p["auto_next"] - time.time()) + (p["auto_left"] - 1) * AUTO_INTERVAL) + 1


@bot.message_handler(commands=['inv'])
@bot.message_handler(func=word("инвентарь"))
@game
def cmd_inv(message):
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)
    uid = message.from_user.id

    lines = [f"{SNOW} Снега: {p['snow']}/{snow_limit(p)} (лимит, уровень {p['snow_level']})",
             f"{ICE} Льда: {p['ice']}/{MAX_ICE}",
             f"{TRIT} Тратила: {p['trit']}/{MAX_TRIT}"]
    if p["collector"]:
        lines.append("⛏ Снегосборщик: собираешь по 2 снега за раз")
    if p["shovel"]:
        lines.append("🏗 Лопата: собираешь по 3 снега за раз, лёд быстрее")
    if p["auto_left"] > 0:
        lines.append(f"🤖 Автосборщик: осталось {fmt_secs(auto_seconds_left(p))} (ещё +{p['auto_left']} снега)")
    if p["cannon"]:
        lines.append(f"💣 Снежная пушка: {p['cannon_ammo']}/{CANNON_MAX_AMMO} снега в запасе")
    if p["heater"]:
        lines.append("🔥 Обогреватель: реген +5 HP")
    lines.extend(poison_lines(p))

    balls = [(k, c) for k, c in p["snowballs"].items() if c > 0 and k in SNOWBALLS]
    if balls:
        lines.append(f"\n⚪ <b>Снежки ({snowball_total(p)}/{MAX_SNOWBALLS}):</b>")
        for key, count in balls:
            sb = SNOWBALLS[key]
            lines.append(f"  {sb['emoji']} {sb['name']}: {count} ({sb_desc(sb)})")
    else:
        lines.append(f"\n⚪ Снежков нет. (0/{MAX_SNOWBALLS})")

    tnt = p["snowballs"].get("tnt", 0)
    if tnt > 0:
        lines.append(f"\n{TRIT} Взрывчатка: {tnt} шт.")

    items = [(k, c) for k, c in p["items"].items() if c > 0 and k in SHOP_ITEMS]
    if items:
        lines.append("\n🎒 <b>Предметы:</b>")
        for key, count in items:
            item = SHOP_ITEMS[key]
            suffix = f"/{MAX_TEA}" if key == "tea" else ""
            lines.append(f"  {item['emoji']} {item['name']}: {count}{suffix}")

    if p["wall"]:
        w = p["wall"]
        lines.append(f"\n🧱 Стена: {w['name']} ({w['defense']}/{w['max_defense']})")

    buttons = []
    if p["items"].get("tea", 0) > 0:
        buttons.append(btn("🍵 Выпить чай (+2 HP)", cb("drink", "tea", uid)))
    buttons.append(btn("⬅️ Закрыть", cb("inv", "close", uid)))
    reply(message, "\n".join(lines), make_markup(buttons))


@bot.callback_query_handler(func=lambda c: c.data.startswith("drink:"))
@sync
def drink_tea(call):
    g = guard(call)
    if not g:
        return
    _arg, p = g

    if is_dead(p):
        answer(call, dead_text(p))
        return
    if p["items"].get("tea", 0) <= 0:
        answer(call, "❌ Нет чая.")
        return
    if p["hp"] >= HP_MAX:
        answer(call, "❤️ HP уже максимальное.")
        return

    p["items"]["tea"] -= 1
    if p["items"]["tea"] <= 0:
        del p["items"]["tea"]
    p["hp"] = min(HP_MAX, p["hp"] + SHOP_ITEMS["tea"]["heal"])
    save_data()

    answer(call, "🍵 +2 HP!")
    safe_delete(call)
    send(call.message.chat.id, f"🍵 {pname(p)} выпил чай. +2 HP. Теперь {p['hp']}/{HP_MAX}.")


@bot.callback_query_handler(func=lambda c: c.data.startswith("inv:"))
@sync
def inv_close(call):
    g = guard(call)
    if not g:
        return
    answer(call)
    safe_delete(call)


# ============================================================
# МАГАЗИН
# ============================================================

def shop_view(p, uid):
    limit = snow_limit(p)
    lines = [f"{SNOW} У тебя {p['snow']}/{limit} снега, {p['ice']}/{MAX_ICE} льда. Что купить?\n"]

    tea = SHOP_ITEMS["tea"]
    lines.append(f"{tea['emoji']} {tea['name']}: +{tea['heal']} HP, цена {price(tea['cost'])} "
                 f"(у тебя {p['items'].get('tea', 0)}/{MAX_TEA})")

    if p["snow_level"] < 5:
        nxt = p["snow_level"] + 1
        ice_cost = LIMIT_UPGRADE_ICE.get(nxt, 0)
        cost_text = price(LIMIT_UPGRADE_COST[nxt])
        if ice_cost:
            cost_text += f" + {price_ice(ice_cost)}"
        lines.append(f"⬆️ Лимит снега: уровень {nxt} (до {SNOW_LIMITS[nxt]}), цена {cost_text}")
        limit_label = f"⬆️ Лимит ({cost_text})"
    else:
        lines.append("⬆️ Лимит снега: максимальный уровень")
        limit_label = "⬆️ Лимит (макс.)"

    if p["collector"]:
        lines.append("⛏ Снегосборщик: куплен")
        col_label = "⛏ Снегосборщик ✅"
    else:
        lines.append(f"⛏ Снегосборщик: по 2 снега за сбор, навсегда, цена {price(COLLECTOR_COST)}")
        col_label = f"⛏ Снегосборщик ({price(COLLECTOR_COST)})"

    if p["shovel"]:
        lines.append("🏗 Лопата: куплена")
        sh_label = "🏗 Лопата ✅"
    else:
        lines.append(f"🏗 Лопата: 3 снега за сбор + лёд быстрее, цена "
                     f"{price(SHOVEL_COST_SNOW)} + {price_ice(SHOVEL_COST_ICE)}")
        sh_label = f"🏗 Лопата ({price(SHOVEL_COST_SNOW)} + {price_ice(SHOVEL_COST_ICE)})"

    lines.append(f"🤖 Автосборщик: {AUTO_TICKS} снега за 3 минуты, цена {price(AUTO_COST)}, одноразовый")

    if p["heater"]:
        lines.append("🔥 Обогреватель: куплен")
        ht_label = "🔥 Обогреватель ✅"
    else:
        lines.append(f"🔥 Обогреватель: реген +5 HP, цена "
                     f"{price(HEATER_COST_SNOW)} + {price_ice(HEATER_COST_ICE)}")
        ht_label = f"🔥 Обогреватель ({price(HEATER_COST_SNOW)} + {price_ice(HEATER_COST_ICE)})"

    if p["cannon"]:
        lines.append("💣 Снежная пушка: куплена")
        cn_label = "💣 Снежная пушка ✅"
    else:
        lines.append(f"💣 Снежная пушка: обороняется автоматически, цена "
                     f"{price(CANNON_COST_SNOW)} + {price_ice(CANNON_COST_ICE)}")
        cn_label = f"💣 Пушка ({price(CANNON_COST_SNOW)} + {price_ice(CANNON_COST_ICE)})"

    lines.append(f"{TRIT} Взрывчатка: {TNT_COST_TRIT} тратила + {price(TNT_COST_SNOW)} (сносит стену полностью)")

    buttons = [
        btn(f"{tea['emoji']} Чай ({price(tea['cost'])})", cb("shop", "tea", uid)),
        btn(limit_label, cb("shop", "limit", uid)),
        btn(col_label, cb("shop", "collector", uid)),
        btn(sh_label, cb("shop", "shovel", uid)),
        btn(f"🤖 Автосборщик ({price(AUTO_COST)})", cb("shop", "auto", uid)),
        btn(ht_label, cb("shop", "heater", uid)),
        btn(cn_label, cb("shop", "cannon", uid)),
        btn(f"{TRIT} Взрывчатка", cb("shop", "tnt", uid)),
    ]
    return "\n".join(lines), make_markup(buttons)


@bot.message_handler(commands=['shop'])
@bot.message_handler(func=word("магазин"))
@game
def cmd_shop(message):
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)

    if is_dead(p):
        reply(message, dead_text(p))
        return
    text, markup = shop_view(p, message.from_user.id)
    reply(message, text, markup)


def buy_done(call, toast, text):
    save_data()
    answer(call, toast)
    send(call.message.chat.id, text)


@bot.callback_query_handler(func=lambda c: c.data.startswith("shop:"))
@sync
def shop_callback(call):
    g = guard(call)
    if not g:
        return
    key, p = g

    if is_dead(p):
        answer(call, dead_text(p))
        return

    limit = snow_limit(p)
    uid = str(call.from_user.id)

    if key == "tea":
        item = SHOP_ITEMS["tea"]
        if p["items"].get("tea", 0) >= MAX_TEA:
            answer(call, f"❌ Лимит чая: {MAX_TEA}. Сначала выпей.", alert=True)
            return
        if p["snow"] < item["cost"]:
            answer(call, f"❌ Не хватает снега. Нужно {price(item['cost'])}.")
            return
        p["snow"] -= item["cost"]
        p["items"]["tea"] = p["items"].get("tea", 0) + 1
        buy_done(call, f"✅ Куплено: {item['name']}!",
                 f"✅ Куплено: {item['emoji']} {item['name']} ({p['items']['tea']}/{MAX_TEA})!\n"
                 f"{SNOW} Осталось снега: {p['snow']}/{limit}")

    elif key == "limit":
        if p["snow_level"] >= 5:
            answer(call, "У вас максимальный уровень лимита снега.", alert=True)
            return
        nxt = p["snow_level"] + 1
        cost_snow = LIMIT_UPGRADE_COST[nxt]
        cost_ice = LIMIT_UPGRADE_ICE.get(nxt, 0)
        if p["snow"] < cost_snow:
            answer(call, f"❌ Не хватает снега. Нужно {price(cost_snow)}.")
            return
        if p["ice"] < cost_ice:
            answer(call, f"❌ Не хватает льда. Нужно {price_ice(cost_ice)}.")
            return
        p["snow"] -= cost_snow
        p["ice"] -= cost_ice
        p["snow_level"] = nxt
        buy_done(call, "⬆️ Лимит улучшен!",
                 f"⬆️ Лимит снега улучшен: уровень {nxt}, максимум {SNOW_LIMITS[nxt]}.\n"
                 f"{SNOW} Осталось снега: {p['snow']}/{SNOW_LIMITS[nxt]}")

    elif key == "collector":
        if p["collector"] or p["shovel"]:
            answer(call, "У тебя уже есть Снегосборщик или Лопата.", alert=True)
            return
        if limit < COLLECTOR_COST:
            answer(call, f"Нужно накопить {price(COLLECTOR_COST)}, а твой лимит {limit}. Улучши лимит.", alert=True)
            return
        if p["snow"] < COLLECTOR_COST:
            answer(call, f"❌ Не хватает снега. Нужно {price(COLLECTOR_COST)}.")
            return
        p["snow"] -= COLLECTOR_COST
        p["collector"] = True
        buy_done(call, "✅ Куплен Снегосборщик!",
                 f"⛏ Куплен Снегосборщик! Теперь за один сбор ты получаешь 2 снега.\n"
                 f"{SNOW} Осталось снега: {p['snow']}/{limit}")
        give_achievement(p, uid, "collector")

    elif key == "shovel":
        if p["shovel"]:
            answer(call, "У тебя уже есть Лопата.", alert=True)
            return
        if p["snow"] < SHOVEL_COST_SNOW:
            answer(call, f"❌ Не хватает снега. Нужно {price(SHOVEL_COST_SNOW)}.")
            return
        if p["ice"] < SHOVEL_COST_ICE:
            answer(call, f"❌ Не хватает льда. Нужно {price_ice(SHOVEL_COST_ICE)}.")
            return
        p["snow"] -= SHOVEL_COST_SNOW
        p["ice"] -= SHOVEL_COST_ICE
        p["shovel"] = True
        buy_done(call, "✅ Куплена Лопата!",
                 f"🏗 Куплена Лопата! Теперь собираешь 3 снега за раз и лёд быстрее.\n"
                 f"{SNOW} Осталось снега: {p['snow']}/{limit}")
        give_achievement(p, uid, "shovel")

    elif key == "auto":
        if p["auto_left"] > 0:
            answer(call, "Автосборщик уже работает. Дождись конца цикла.", alert=True)
            return
        if limit < AUTO_COST:
            answer(call, f"Нужно накопить {price(AUTO_COST)}, а твой лимит {limit}. Улучши лимит.", alert=True)
            return
        if p["snow"] < AUTO_COST:
            answer(call, f"❌ Не хватает снега. Нужно {price(AUTO_COST)}.")
            return
        p["snow"] -= AUTO_COST
        p["auto_left"] = AUTO_TICKS
        p["auto_next"] = time.time() + AUTO_INTERVAL
        buy_done(call, "🤖 Автосборщик запущен!",
                 f"🤖 Автосборщик запущен: {AUTO_TICKS} снега за 3 минуты. "
                 f"Снег идёт молча, лишнее сверх лимита ({limit}) пропадает.\n"
                 f"{SNOW} Сейчас снега: {p['snow']}/{limit}")

    elif key == "heater":
        if p["heater"]:
            answer(call, "У тебя уже есть Обогреватель.", alert=True)
            return
        if p["snow"] < HEATER_COST_SNOW:
            answer(call, f"❌ Не хватает снега. Нужно {price(HEATER_COST_SNOW)}.")
            return
        if p["ice"] < HEATER_COST_ICE:
            answer(call, f"❌ Не хватает льда. Нужно {price_ice(HEATER_COST_ICE)}.")
            return
        p["snow"] -= HEATER_COST_SNOW
        p["ice"] -= HEATER_COST_ICE
        p["heater"] = True
        buy_done(call, "🔥 Куплен Обогреватель!",
                 f"🔥 Куплен Обогреватель! Теперь реген +{HP_REGEN_AMOUNT_HEATER} HP каждые 3 минуты.\n"
                 f"{SNOW} Осталось снега: {p['snow']}/{limit}")

    elif key == "cannon":
        if p["cannon"]:
            answer(call, "У тебя уже есть Снежная пушка.", alert=True)
            return
        if p["snow"] < CANNON_COST_SNOW:
            answer(call, f"❌ Не хватает снега. Нужно {price(CANNON_COST_SNOW)}.")
            return
        if p["ice"] < CANNON_COST_ICE:
            answer(call, f"❌ Не хватает льда. Нужно {price_ice(CANNON_COST_ICE)}.")
            return
        p["snow"] -= CANNON_COST_SNOW
        p["ice"] -= CANNON_COST_ICE
        p["cannon"] = True
        buy_done(call, "💣 Куплена Снежная пушка!",
                 f"💣 Куплена Снежная пушка! Заправляй снегом в «Защите», "
                 f"она автоматически отвечает средним снежком на любой бросок в тебя.\n"
                 f"{SNOW} Осталось снега: {p['snow']}/{limit}")

    elif key == "tnt":
        if p["trit"] < TNT_COST_TRIT:
            answer(call, f"❌ Не хватает тратила. Нужно {TNT_COST_TRIT}.")
            return
        if p["snow"] < TNT_COST_SNOW:
            answer(call, f"❌ Не хватает снега. Нужно {price(TNT_COST_SNOW)}.")
            return
        if p["snowballs"].get("tnt", 0) >= MAX_TRIT:
            answer(call, f"❌ Лимит взрывчатки: {MAX_TRIT}.", alert=True)
            return
        p["trit"] -= TNT_COST_TRIT
        p["snow"] -= TNT_COST_SNOW
        p["snowballs"]["tnt"] = p["snowballs"].get("tnt", 0) + 1
        buy_done(call, "🧨 Скрафчена взрывчатка!",
                 f"🧨 Скрафчена взрывчатка! Она в снежках, выбирается при броске.\n"
                 f"{SNOW} Осталось снега: {p['snow']}/{limit}")

    else:
        answer(call)


# ============================================================
# ЗАЩИТА (СТЕНЫ + ПУШКА)
# ============================================================

def brown_block_text(p):
    return (f"💩 У вас говно! Вы не можете построить защиту. "
            f"Подожди {fmt_secs(poison_seconds(p, 'brown'))}.")


@bot.message_handler(commands=['defend'])
@bot.message_handler(func=word("защита"))
@game
def cmd_defend(message):
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)

    if is_dead(p):
        reply(message, dead_text(p))
        return
    if has_brown_poison(p):
        reply(message, brown_block_text(p))
        return

    uid = message.from_user.id
    lines = [f"{SNOW} У тебя {p['snow']}/{snow_limit(p)} снега."]
    if p["wall"]:
        w = p["wall"]
        lines.append(f"🧱 Текущая стена: {w['name']} ({w['defense']}/{w['max_defense']})")
        lines.append("Ту же стену можно купить снова, чтобы починить, если она повреждена.")
    lines.append("Что построить?\n")

    buttons = []
    for key, w in WALLS.items():
        lines.append(f"{w['emoji']} {w['name']}: защита {w['defense']}, цена {price(w['cost'])}")
        buttons.append(btn(f"{w['emoji']} {w['name']} ({price(w['cost'])})", cb("wall", key, uid)))

    if p["cannon"]:
        lines.append(f"💣 Снежная пушка: запас {p['cannon_ammo']}/{CANNON_MAX_AMMO}")
        buttons.append(btn(f"💣 Заправить пушку ({p['cannon_ammo']}/{CANNON_MAX_AMMO})", cb("wall", "cannon", uid)))

    reply(message, "\n".join(lines), make_markup(buttons))


@bot.callback_query_handler(func=lambda c: c.data.startswith("wall:"))
@sync
def wall_callback(call):
    g = guard(call)
    if not g:
        return
    key, p = g

    if is_dead(p):
        answer(call, dead_text(p))
        return
    if has_brown_poison(p):
        answer(call, brown_block_text(p), alert=True)
        return

    if key == "cannon":
        if not p["cannon"]:
            answer(call, "У тебя нет снежной пушки.")
            return
        answer(call)
        safe_delete(call)
        if p["cannon_ammo"] <= 0:
            msg = ("💣 Пушка пустая. Введи число снега для первой заправки от 3 до 30 "
                   "(например: «10» или «заправить 10»).")
        else:
            msg = (f"💣 В пушке {p['cannon_ammo']}/{CANNON_MAX_AMMO}. "
                   f"Введи число снега для дозаправки (например: «10» или «заправить 10»).")
        bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
        return

    w = WALLS.get(key)
    if not w:
        answer(call)
        return

    repair = False
    cur = p["wall"]
    if cur:
        order = list(WALLS.keys())
        cur_idx = order.index(cur["type"]) if cur.get("type") in order else -1
        new_idx = order.index(key)
        if new_idx < cur_idx:
            answer(call, "❌ Нельзя заменить стену на более слабую.")
            return
        if new_idx == cur_idx:
            if cur["defense"] >= cur["max_defense"]:
                answer(call, "❌ Стена целая, чинить нечего.")
                return
            repair = True

    if p["snow"] < w["cost"]:
        answer(call, f"❌ Не хватает снега. Нужно {price(w['cost'])}.")
        return

    p["snow"] -= w["cost"]
    p["wall"] = {
        "type": key,
        "name": w["name"],
        "defense": w["defense"],
        "max_defense": w["defense"],
        "emoji": w["emoji"],
    }
    save_data()

    if repair:
        answer(call, f"🔧 {w['name']} починена!")
        title = f"🔧 Ты починил {w['emoji']} {w['name']} до полной защиты!"
    else:
        answer(call, f"✅ Построена {w['name']}!")
        title = f"✅ Ты построил {w['emoji']} {w['name']}!"
    safe_delete(call)
    send(call.message.chat.id,
         f"{title}\n🧱 Защита: {w['defense']}/{w['defense']}\n"
         f"{SNOW} Осталось снега: {p['snow']}/{snow_limit(p)}")
    if key == "igloo":
        give_achievement(p, str(call.from_user.id), "igloo")


def reload_cannon(p, amount, message):
    if is_dead(p):
        reply(message, dead_text(p))
        return
    if not p["cannon"]:
        reply(message, "У тебя нет снежной пушки.")
        return

    current = p["cannon_ammo"]
    # первый раз — минимум 3, дальше — можно хоть по 1
    if current == 0 and amount < CANNON_FIRST_MIN:
        reply(message, f"❌ Первая заправка — минимум {CANNON_FIRST_MIN} снега.")
        return
    if amount < 1:
        reply(message, "❌ Минимум 1 снег.")
        return
    if amount > CANNON_MAX_AMMO:
        reply(message, f"❌ Максимум {CANNON_MAX_AMMO} снега за раз.")
        return
    if current + amount > CANNON_MAX_AMMO:
        reply(message, f"❌ В пушке уже {current}/{CANNON_MAX_AMMO}. "
                       f"Можно добавить не больше {CANNON_MAX_AMMO - current}.")
        return
    if p["snow"] < amount:
        reply(message, f"❌ Не хватает снега. У тебя {p['snow']}.")
        return

    p["snow"] -= amount
    p["cannon_ammo"] += amount
    save_data()
    reply(message, f"💣 Пушка заправлена: {p['cannon_ammo']}/{CANNON_MAX_AMMO} снега.")


@bot.message_handler(commands=['reload'])
@bot.message_handler(func=starts("заправить"))
@game
def cmd_reload(message):
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)

    args = args_of(message)
    if not args or not args[0].isdigit():
        reply(message, "❌ Напиши число снега для заправки.")
        return

    reload_cannon(p, int(args[0]), message)


@bot.message_handler(func=word(*[str(i) for i in range(1, CANNON_MAX_AMMO + 1)]))
@game
def cmd_reload_number(message):
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)

    if not p.get("cannon") or is_dead(p):
        return

    try:
        amount = int(norm_text(message))
    except ValueError:
        return
    reload_cannon(p, amount, message)


# ============================================================
# ПЕРЕДАЧА СНЕГА
# ============================================================

@bot.message_handler(commands=['give'])
@bot.message_handler(func=starts("передать"))
@game
def cmd_give(message):
    cmd = is_command(message)
    args = args_of(message)
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)

    if not cmd and args and not args_look_like_command(args) and message.reply_to_message is None:
        return

    target_id, err = find_target(message, args)
    if err:
        reply(message, err)
        return

    amount = None
    for tok in args:
        if tok.isdigit():
            amount = int(tok)
            break

    usage = ("🎁 Как передать снег:\n"
             "• ответом на сообщение: «передать 3»\n"
             "• по нику: «передать 3 @ник» или /give 3 @ник")
    if target_id is None or amount is None:
        reply(message, usage)
        return

    if is_dead(p):
        reply(message, dead_text(p))
        return
    if target_id == message.from_user.id:
        reply(message, "❌ Нельзя передавать снег себе.")
        return
    if amount < 1:
        reply(message, "❌ Передать можно от 1 снега.")
        return
    if amount > GIVE_LIMIT:
        reply(message, f"❌ Нельзя передать больше {GIVE_LIMIT} снега за минуту.")
        return

    t = get_player(target_id)
    if is_dead(t):
        reply(message, f"💀 {pname(t)} мёртв, ему нельзя передать снег.")
        return

    now = time.time()
    if p["last_give"] and now - p["last_give"] >= GIVE_COOLDOWN:
        p["last_give"] = 0
        p["give_total"] = 0

    if p["give_total"] + amount > GIVE_LIMIT:
        wait = int(math.ceil(GIVE_COOLDOWN - (now - p["last_give"])))
        text = f"⏳ Лимит передачи закончен. Жди {wait} сек."
        rest = GIVE_LIMIT - p["give_total"]
        if rest > 0:
            text += f"\nСейчас можно передать ещё не больше {rest}."
        reply(message, text)
        return

    if p["snow"] < amount:
        reply(message, f"❌ Не хватает снега. У тебя {p['snow']}.")
        return

    room = snow_limit(t) - t["snow"]
    if room < amount:
        reply(message, f"❌ У {pname(t)} лимит снега {t['snow']}/{snow_limit(t)}, "
                       f"он может принять не больше {max(room, 0)}.")
        return

    p["snow"] -= amount
    t["snow"] += amount
    if not p["last_give"]:
        p["last_give"] = now
    p["give_total"] += amount
    save_data()

    rest = GIVE_LIMIT - p["give_total"]
    wait = int(math.ceil(GIVE_COOLDOWN - (now - p["last_give"])))
    reply(message,
          f"🎁 {pname(p)} передал {amount} снега игроку {pname(t)}.\n"
          f"{SNOW} У тебя: {p['snow']}/{snow_limit(p)}. "
          f"Ещё можно передать: {rest} (лимит обновится через {wait} сек.)")


# ============================================================
# БРОСОК СНЕЖКА
# ============================================================

@bot.message_handler(commands=['throw'])
@bot.message_handler(func=starts("бросить"))
@game
def cmd_throw(message):
    cmd = is_command(message)
    args = args_of(message)
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)

    if not cmd and args and not any(a.startswith("@") for a in args) and message.reply_to_message is None:
        return

    target_id, err = find_target(message, args)
    if err:
        reply(message, err)
        return

    if is_dead(p):
        reply(message, dead_text(p))
        return
    if target_id is None:
        reply(message, "🎯 Ответь на сообщение игрока или напиши ник: «бросить @ник»")
        return
    if target_id == message.from_user.id:
        reply(message, "❌ Нельзя кидать в себя.")
        return

    target = get_player(target_id)
    if is_dead(target):
        reply(message, f"💀 {pname(target)} уже мёртв. Возрождение через {fmt_secs(dead_left(target))}.")
        return

    available = [(k, c) for k, c in p["snowballs"].items() if c > 0 and (k in SNOWBALLS or k == "tnt")]
    if not available:
        reply(message, "❌ У тебя нет снежков. Слепи сначала.")
        return

    uid = message.from_user.id
    lines = [f"🎯 В кого: {pname(target)}? Выбери снежок:\n"]
    buttons = []
    for key, count in available:
        if key == "tnt":
            lines.append(f"{TRIT} Взрывчатка ×{count}: сносит стену полностью")
            buttons.append(btn(f"{TRIT} Взрывчатка ×{count}", cb("throw", f"tnt|{target_id}", uid)))
        else:
            sb = SNOWBALLS[key]
            lines.append(f"{sb['emoji']} {sb['name']} ×{count}: {sb_desc(sb)}")
            buttons.append(btn(f"{sb['emoji']} {sb['name']} ×{count}", cb("throw", f"{key}|{target_id}", uid)))
    reply(message, "\n".join(lines), make_markup(buttons))


@bot.callback_query_handler(func=lambda c: c.data.startswith("throw:"))
@sync
def throw_callback(call):
    g = guard(call)
    if not g:
        return
    arg, p = g

    try:
        key, target_id = arg.split("|")
        target_id = int(target_id)
    except ValueError:
        answer(call)
        return

    if is_dead(p):
        answer(call, dead_text(p))
        return

    if key == "tnt":
        if p["snowballs"].get("tnt", 0) <= 0:
            answer(call, "❌ Нет взрывчатки.")
            return
        target = get_player(target_id)
        if is_dead(target):
            answer(call, "Игрок уже мёртв.")
            return
        p["snowballs"]["tnt"] -= 1
        if p["snowballs"]["tnt"] <= 0:
            del p["snowballs"]["tnt"]
        if target["wall"]:
            wall_name = target["wall"]["name"]
            target["wall"] = None
            save_data()
            answer(call, "💥 Стена взорвана!")
            safe_delete(call)
            send(call.message.chat.id,
                 f"💥 {pname(p)} взорвал {wall_name} игрока {pname(target)}!")
            give_achievement(p, str(call.from_user.id), "tnt_wall")
        else:
            save_data()
            answer(call, "💨 Взрывчатка упала, но не взорвалась.")
            safe_delete(call)
            send(call.message.chat.id,
                 f"💨 {pname(p)} бросил взрывчатку в {pname(target)}, но у него нет стены. "
                 f"Она упала и не взорвалась.")
        cannon_return_fire(target, p)
        return

    if p["snowballs"].get(key, 0) <= 0 or key not in SNOWBALLS:
        answer(call, "❌ Нет такого снежка.")
        return

    target = get_player(target_id)
    if is_dead(target):
        answer(call, f"Игрок уже мёртв. Возрождение через {fmt_secs(dead_left(target))}.")
        return

    sb = SNOWBALLS[key]
    kind = sb.get("poison")
    attacker = pname(p)
    victim = pname(target)

    p["snowballs"][key] -= 1
    if p["snowballs"][key] <= 0:
        del p["snowballs"][key]

    if random.randint(1, 100) <= MISS_CHANCE:
        save_data()
        answer(call, "💨 Промах!")
        safe_delete(call)
        send(call.message.chat.id, f"💨 {attacker} промахнулся! Снежок улетел в пустоту.")
        cannon_return_fire(target, p)
        return

    damage = sb["damage"]
    defense_broken = False
    leftover = 0
    wall_hit = False
    poisoned = False

    wall = target["wall"]
    if wall:
        if kind == "yellow":
            wall["defense"] -= 1
            if wall["defense"] <= 0:
                target["wall"] = None
                defense_broken = True
            damage = 0
            wall_hit = True
            poisoned = False
        elif kind == "brown":
            wall["defense"] -= 2
            if wall["defense"] <= 0:
                target["wall"] = None
                defense_broken = True
            damage = 0
            wall_hit = True
            poisoned = False
        else:
            if damage >= wall["defense"]:
                leftover = damage - wall["defense"]
                target["wall"] = None
                defense_broken = True
                damage = leftover // 2
            else:
                wall["defense"] -= damage
                damage = 0
                wall_hit = True
    else:
        if kind:
            poisoned = True

    killed = False
    if damage > 0:
        dealt = min(damage, target["hp"])
        target["hp"] -= damage
        record_damage(call.from_user.id, target_id, dealt)
        if target["hp"] <= 0:
            killed = True
            p["stats"]["kills"] += 1
            die(target)

    if poisoned and not killed:
        add_poison(target, kind, call.from_user.id)

    if key == "super":
        give_achievement(p, str(call.from_user.id), "super_throw")

    if target["hp"] == 1 and not killed:
        target["one_hp_until"] = time.time() + 60
    elif target["hp"] > 1:
        target["one_hp_until"] = 0

    save_data()
    answer(call, f"💥 {sb['name']} попал!")
    safe_delete(call)

    if killed:
        send(call.message.chat.id,
             f"💥 {attacker} попал в {victim}!\n"
             f"💀 {victim} был убит {attacker}!\n"
             f"⏳ Возрождение через {fmt_secs(DEATH_TIME)}.")
        give_achievement(p, str(call.from_user.id), "first_kill")
        cannon_return_fire(target, p)
        return

    msg = f"💥 {attacker} попал в {victim}!\n"
    if defense_broken:
        if kind in ("yellow", "brown"):
            msg += "🧱 Стена разрушена!\n"
        else:
            msg += f"🧱 Стена разрушена! Остаток урона: {leftover} (половина — {damage})\n"
    elif wall_hit:
        msg += "🧱 Стена выдержала удар!\n"
    msg += f"❤️ У {victim} {target['hp']}/{HP_MAX} HP"
    if target["wall"]:
        msg += f"\n🧱 Стена: {target['wall']['defense']}/{target['wall']['max_defense']}"
    if poisoned:
        if kind == "yellow":
            msg += f"\n☠️ {victim} отравлен мочой! (1 HP/15 сек)"
        else:
            msg += f"\n💩 {victim} отравлен! (5 HP/12 сек, стена заблокирована)"
    send(call.message.chat.id, msg)

    cannon_return_fire(target, p)


def cannon_return_fire(defender, attacker):
    if not defender.get("cannon"):
        return
    if defender.get("cannon_ammo", 0) < 3:
        return
    if is_dead(defender):
        return
    if is_dead(attacker):
        return
    defender["cannon_ammo"] -= 3
    save_data()

    def fire():
        time.sleep(1)
        try:
            if is_dead(defender) or is_dead(attacker):
                return
            dmg = 3
            wall = attacker["wall"]
            if wall:
                if dmg >= wall["defense"]:
                    leftover = dmg - wall["defense"]
                    attacker["wall"] = None
                    dmg = leftover // 2
                else:
                    wall["defense"] -= dmg
                    dmg = 0
            killed = False
            if dmg > 0:
                attacker["hp"] -= dmg
                if attacker["hp"] <= 0:
                    attacker["hp"] = 0
                    killed = True
                    die(attacker)
            save_data()
            if killed:
                group_send(f"💣 Снежная пушка {pname(defender)} убила {pname(attacker)}!")
                give_achievement(defender, "", "cannon_kill")
            else:
                group_send(f"💣 Снежная пушка {pname(defender)} отвечает средним снежком в {pname(attacker)}! "
                           f"У него {attacker['hp']}/{HP_MAX} HP.")
        except Exception as e:
            print(f"[cannon] ошибка: {e}")

    threading.Thread(target=fire, daemon=True).start()


# ============================================================
# СТАТУС
# ============================================================

@bot.message_handler(commands=['status'])
@bot.message_handler(func=word("статус"))
@game
def cmd_status(message):
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)

    lines = [
        f"👤 {pname(p)}",
        f"❤️ HP: {p['hp']}/{HP_MAX}",
        f"{SNOW} Снег: {p['snow']}/{snow_limit(p)}",
        f"{ICE} Лёд: {p['ice']}/{MAX_ICE}",
        f"{TRIT} Тратил: {p['trit']}/{MAX_TRIT}",
        f"⬆️ Лимит снега: уровень {p['snow_level']} из 5",
        f"⚪ Снежки: {snowball_total(p)}/{MAX_SNOWBALLS}",
    ]
    tnt = p["snowballs"].get("tnt", 0)
    if tnt > 0:
        lines.append(f"{TRIT} Взрывчатка: {tnt}")
    if p["collector"]:
        lines.append("⛏ Снегосборщик: есть")
    if p["shovel"]:
        lines.append("🏗 Лопата: есть")
    if p["heater"]:
        lines.append("🔥 Обогреватель: есть")
    if p["cannon"]:
        lines.append(f"💣 Пушка: {p['cannon_ammo']}/{CANNON_MAX_AMMO}")
    if p["auto_left"] > 0:
        lines.append(f"🤖 Автосборщик: ещё {fmt_secs(auto_seconds_left(p))}")
    if p["wall"]:
        w = p["wall"]
        lines.append(f"🧱 Стена: {w['name']} ({w['defense']}/{w['max_defense']})")
    lines.extend(poison_lines(p))
    if is_dead(p):
        lines.append(dead_text(p))
    reply(message, "\n".join(lines))


# ============================================================
# ЛИДЕРЫ
# ============================================================

MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}


def top_block(title, field, limit=10):
    rows = []
    for uid, p in players.items():
        p = fix_player(p)
        value = p["stats"][field]
        if value > 0:
            rows.append((value, p.get("name") or "Игрок"))
    rows.sort(key=lambda r: -r[0])
    lines = [title]
    if not rows:
        lines.append("  пока пусто")
    for i, (value, name) in enumerate(rows[:limit], 1):
        lines.append(f"{MEDALS.get(i, str(i) + '.')} {esc(name)} — {value}")
    return "\n".join(lines)


@bot.message_handler(commands=['leaders'])
@bot.message_handler(func=word("лидеры"))
@game
def cmd_leaders(message):
    text = "🏆 <b>Лидеры</b>\n\n" + "\n\n".join([
        top_block("💥 <b>Урон</b>", "damage"),
        top_block(f"{SNOW} <b>Добыто снега</b>", "snow"),
        top_block(f"{ICE} <b>Добыто льда</b>", "ice"),
        top_block("💀 <b>Убийства</b>", "kills"),
    ])
    markup = make_markup([btn("📊 Мой урон по игрокам", cb("leaders", "mine", message.from_user.id))])
    reply(message, text, markup)


@bot.callback_query_handler(func=lambda c: c.data.startswith("leaders:"))
@sync
def leaders_callback(call):
    g = guard(call)
    if not g:
        return
    _arg, p = g

    to = p["stats"]["damage_to"]
    if not to:
        answer(call, "Ты ещё никому не нанёс урон.", alert=True)
        return
    lines = [f"📊 <b>Урон игрока {pname(p)}</b> (всего {p['stats']['damage']}):"]
    for victim_uid, amount in sorted(to.items(), key=lambda kv: -kv[1]):
        name = (players.get(victim_uid) or {}).get("name") or "Игрок"
        lines.append(f"• {esc(name)} — {amount}")
    answer(call)
    send(call.message.chat.id, "\n".join(lines))


# ============================================================
# АЧИВКИ
# ============================================================

@bot.message_handler(commands=['achievements'])
@bot.message_handler(func=word("ачивки"))
@game
def cmd_achievements(message):
    p = get_player(message.from_user.id)
    set_name(p, message.from_user)

    check_progress_achievements(p, str(message.from_user.id))

    got = p.get("achievements", [])
    total = len(ACHIEVEMENTS)
    lines = [f"🏆 <b>Ачивки {pname(p)}</b> ({len(got)}/{total})\n"]
    for code, ach in ACHIEVEMENTS.items():
        if code in got:
            lines.append(f"✅ {ach['name']} — {ach['desc']}")
        else:
            lines.append(f"🔒 ??? — {ach['desc']}")
    reply(message, "\n".join(lines))


# ============================================================
# ХЕЛП
# ============================================================

@bot.message_handler(commands=['help'])
@bot.message_handler(func=word("хелп"))
@game
def cmd_help(message):
    text = (
        f"{SNOW} <b>Снежный бот: хелп</b>\n\n"
        f"Игра работает только в этом чате. Цены указаны в снеге ({SNOW}) и льде ({ICE}).\n\n"
        f"<b>Сбор снега:</b> /snow или «снег». Кулдаун {COLLECT_COOLDOWN} сек. "
        "Лимиты: 10, 20, 30, 50, 75 (уровни 1–5).\n"
        f"<b>Добыча льда:</b> /ice или «лёд». Кулдаун {ICE_COOLDOWN} сек (с лопатой {ICE_COOLDOWN_SHOVEL}). "
        f"Открывается с 4 уровня лимита. Лимит {MAX_ICE}.\n"
        f"<b>Лепка:</b> /craft или «лепить». Максимум {MAX_SNOWBALLS} снежков.\n"
        "<b>Инвентарь:</b> /inv или «инвентарь»\n"
        "<b>Статус:</b> /status или «статус»\n"
        "<b>Лидеры:</b> /leaders или «лидеры»\n"
        "<b>Ачивки:</b> /achievements или «ачивки»\n\n"
        "<b>Бросок:</b> /throw или «бросить». Ответом или «бросить @ник».\n"
        f"<b>Передача снега:</b> /give или «передать». Ответом «передать 3» или «передать 3 @ник». "
        f"Не больше {GIVE_LIMIT}{SNOW} в минуту.\n\n"
        "<b>Защита:</b> /defend или «защита». Повреждённую стену можно починить, купив её снова.\n\n"
        "<b>Магазин:</b> /shop или «магазин»\n"
        f"• 🍵 Чай ({price(SHOP_ITEMS['tea']['cost'])}): +2 HP, не больше {MAX_TEA}\n"
        f"• ⬆️ Лимит снега: уровни 2–5\n"
        f"• ⛏ Снегосборщик ({price(COLLECTOR_COST)}): по 2 снега за сбор, навсегда\n"
        f"• 🏗 Лопата ({price(SHOVEL_COST_SNOW)} + {price_ice(SHOVEL_COST_ICE)}): 3 снега за сбор, лёд быстрее\n"
        f"• 🤖 Автосборщик ({price(AUTO_COST)}): {AUTO_TICKS}{SNOW} за 3 минуты\n"
        f"• 🔥 Обогреватель ({price(HEATER_COST_SNOW)} + {price_ice(HEATER_COST_ICE)}): реген +5 HP\n"
        f"• 💣 Снежная пушка ({price(CANNON_COST_SNOW)} + {price_ice(CANNON_COST_ICE)}): "
        f"автоответ средним снежком, заправка снегом 3–30 (первый раз минимум 3, дальше по 1)\n"
        f"• {TRIT} Взрывчатка: {TNT_COST_TRIT} тратила + {price(TNT_COST_SNOW)}, сносит стену полностью\n\n"
        f"<b>Тратил:</b> шанс {TRIT_CHANCE}% при копании снега, лимит {MAX_TRIT}.\n\n"
        "<b>Снежки:</b>\n"
        + "\n".join(f"• {sb['emoji']} {sb['name']}: {sb_desc(sb)}, {price(sb['cost'])}"
                    for sb in SNOWBALLS.values()) + "\n\n"
        "<b>Отравления</b> суммируются. Пока действует коричневое, стену строить и чинить нельзя. "
        "Отравление не действует, пока у цели есть стена.\n\n"
        "<b>Стены:</b>\n"
        + "\n".join(f"• {w['emoji']} {w['name']}: защита {w['defense']}, {price(w['cost'])}"
                    for w in WALLS.values()) + "\n\n"
        f"<b>HP и смерть:</b> HP {HP_MAX}. Каждые 3 минуты всем +{HP_REGEN_AMOUNT} HP "
        f"(с обогревателем +{HP_REGEN_AMOUNT_HEATER}). "
        f"При HP 0 смерть на {fmt_secs(DEATH_TIME)}, инвентарь пропадает, "
        f"уровень лимита и улучшения понижаются на 1."
    )
    reply(message, text)


# ============================================================
# ФОНОВЫЙ ЦИКЛ
# ============================================================

def bg_tick():
    outbox = []
    now = time.time()
    changed = False

    with LOCK:
        last = meta.get("last_regen")
        if last is None:
            meta["last_regen"] = now
            changed = True
        elif now - last >= HP_REGEN_INTERVAL:
            wounded = []
            for uid, p in players.items():
                fix_player(p)
                if p["dead_until"] == 0 and p["hp"] < HP_MAX:
                    heal = HP_REGEN_AMOUNT_HEATER if p.get("heater") else HP_REGEN_AMOUNT
                    p["hp"] = min(HP_MAX, p["hp"] + heal)
                    wounded.append((p, heal))
            meta["last_regen"] = now
            changed = True
            if wounded:
                lines = ["❤️ Всем +HP!"]
                for p, heal in wounded:
                    lines.append(f"{pname(p)}: +{heal} HP → {p['hp']}/{HP_MAX}")
                outbox.append("\n".join(lines))

        for uid, p in list(players.items()):
            fix_player(p)

            if p["dead_until"] > 0 and now >= p["dead_until"]:
                p["dead_until"] = 0
                p["hp"] = HP_MAX
                changed = True
                outbox.append(f"🔄 {pname(p)} возродился! HP {HP_MAX}/{HP_MAX}.")
                continue
            if p["dead_until"] > 0:
                continue

            if p.get("one_hp_until", 0) and now >= p["one_hp_until"]:
                if p["hp"] == 1:
                    give_achievement(p, uid, "one_hp")
                p["one_hp_until"] = 0
                changed = True

            if not p.get("wall"):
                died = False
                alive = []
                for e in p["poisons"]:
                    interval = POISONS[e["kind"]]["interval"]
                    while e["left"] > 0 and now >= e["next"] - 0.001:
                        p["hp"] -= 1
                        e["left"] -= 1
                        e["next"] += interval
                        changed = True
                        by = e.get("by")
                        if by and by in players:
                            record_damage(by, uid, 1)
                        if p["hp"] <= 0:
                            killer = players.get(by) if by else None
                            icon = "💩" if e["kind"] == "brown" else "☠️"
                            if killer is not None and by != uid:
                                fix_player(killer)["stats"]["kills"] += 1
                                outbox.append(f"{icon} {pname(p)} умер от отравления {pname(killer)}! "
                                              f"Возрождение через {fmt_secs(DEATH_TIME)}.")
                                give_achievement(killer, by, "poison_kill")
                                give_achievement(killer, by, "first_kill")
                            else:
                                outbox.append(f"{icon} {pname(p)} умер от отравления! "
                                              f"Возрождение через {fmt_secs(DEATH_TIME)}.")
                            die(p)
                            died = True
                            break
                    if died:
                        break
                    if e["left"] > 0:
                        alive.append(e)
                if died:
                    continue
                if len(alive) != len(p["poisons"]):
                    p["poisons"] = alive
                    changed = True

            if p["auto_left"] > 0:
                while p["auto_left"] > 0 and now >= p["auto_next"] - 0.001:
                    add_snow(p, 1)
                    p["auto_left"] -= 1
                    p["auto_next"] += AUTO_INTERVAL
                    changed = True
                if p["auto_left"] <= 0:
                    p["auto_left"] = 0
                    p["auto_next"] = 0

        if changed:
            save_data()

    for text in outbox:
        group_send(text)


def bg_loop():
    while True:
        time.sleep(1)
        try:
            bg_tick()
        except Exception as e:
            print(f"[bg] ошибка: {e}")

# ============================================================
# СОХРАНЕНИЕ / ЗАГРУЗКА ДАННЫХ (только для Мастера)
# ============================================================

@bot.message_handler(commands=['dump'])
def cmd_dump(message):
    if message.from_user.id != MASTER_ID:
        return
    try:
        with open(DATA_FILE, "rb") as f:
            bot.send_document(message.chat.id, f)
        bot.reply_to(message, "✅ Данные отправлены. Сохрани файл.")
    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")


@bot.message_handler(commands=['load'])
def cmd_load(message):
    if message.from_user.id != MASTER_ID:
        return
    bot.reply_to(message, "📤 Отправь файл snow_data.json")
    bot.register_next_step_handler(message, receive_data)


def receive_data(message):
    if message.from_user.id != MASTER_ID:
        return
    if not message.document:
        bot.reply_to(message, "❌ Это не файл. Отправь snow_data.json")
        return
    try:
        file_info = bot.get_file(message.document.file_id)
        downloaded = bot.download_file(file_info.file_path)
        with open(DATA_FILE, "wb") as f:
            f.write(downloaded)
        global players, meta
        players, meta = load_data()
        bot.reply_to(message, "✅ Данные загружены.")
    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")
        
# ============================================================
# FLASK-СЕРВЕР ДЛЯ RENDER (health-check)
# ============================================================

app = Flask(__name__)


@app.route("/")
@app.route("/health")
def health():
    return "OK"


def run_flask():
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))


# ============================================================
# ПИНГ САМОГО СЕБЯ (чтобы Render не засыпал)
# ============================================================

def self_ping_loop():
    url = os.environ.get("SELF_URL")
    if not url:
        return
    while True:
        time.sleep(240)
        try:
            requests.get(url, timeout=10)
        except Exception as e:
            print(f"[ping] ошибка: {e}")


if __name__ == "__main__":
    for uid, p in players.items():
        fix_player(p)
        if p.get("collector"):
            give_achievement(p, uid, "collector")
        if p["stats"]["snow"] >= 1000:
            give_achievement(p, uid, "snow_1000")
        if p["stats"]["ice"] >= 30:
            give_achievement(p, uid, "ice_30")
    save_data()

    threading.Thread(target=bg_loop, daemon=True).start()
    threading.Thread(target=run_flask, daemon=True).start()
    threading.Thread(target=self_ping_loop, daemon=True).start()

    print("Снежный бот запущен.")
    bot.delete_webhook(drop_pending_updates=True)
    bot.infinity_polling(skip_pending=True)
