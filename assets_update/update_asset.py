import xmlrpc.client
import pandas as pd
from dotenv import load_dotenv
import os
import re
import ssl
import certifi

from conn_asset import add_new_options  
from odoo_asset import new_asset
from ticket_asset import add_choices_to_field

load_dotenv()

#Credenciales Freshdesk
api_key_fresh = os.getenv('Fresh_API_KEY')
domain_fresh = os.getenv('Fresh_domain')

#credenciales Odoo
url = os.getenv('URL_Odoo')
db = os.getenv('DB_Odoo')
username = os.getenv('USER_Odoo')
password = os.getenv('ODOO_API_KEY')

#Credenciales Connecteam
API_KEY = os.getenv('CONNECTEAM_API_KEY')

#SSL
os.environ['SSL_CERT_FILE'] = certifi.where()

UNIDADES = {'d': 'day', 's': 'week', 'm': 'month', 'a': 'year'}


def pedir_frecuencia(i):
    while True:
        valor = input(f'Frecuencia de mantención {i} (Enter = 6): ').strip() or '6'
        if valor.isdecimal() and int(valor) > 0:
            break
        print('La frecuencia debe ser un número entero mayor a 0.')

    while True:
        unidad = input(f'Unidad {i}: d=día, s=semana, m=mes, a=año (Enter = m): ').strip().lower() or 'm'
        if unidad in UNIDADES:
            break
        print('Unidad no válida.')

    return int(valor), UNIDADES[unidad]


asset_list = []
i = 1
while True:
    asset = []
    name = input(f'Nombre asset {i}: ').strip()
    asset_id = input(f'ID asset {i}: ').strip()
    coordenadas = input(f'Coordenadas (latitud, longitud) {i} (Enter si no hay): ').strip()
    frecuencia, unidad = pedir_frecuencia(i)
    i += 1

    asset.append(name)
    asset.append(asset_id)
    asset.append(coordenadas)
    asset.append(frecuencia)
    asset.append(unidad)
    asset_list.append(asset)

    print('-------------------------------------------')
    continuar = input('¿Desea agregar otro asset? (s/n): ')
    if continuar.lower() != 's':
        break


#Actualizando Odoo. Va primero porque valida los datos: si rechaza un punto,
#ese punto no se agrega en Freshdesk ni en Connecteam
assets_name = new_asset(asset_list,
        url,
        db,
        username,
        password)

rechazados = [asset[0] for asset in asset_list if asset[0] not in assets_name]
if rechazados:
    print('No disponibles en Odoo, se omiten en Freshdesk y Connecteam:')
    for name in rechazados:
        print(f'   - {name}')

if not assets_name:
    raise SystemExit('Ningún punto disponible en Odoo. No se actualizó Freshdesk ni Connecteam.')

#Actualizando Freshdesk
add_choices_to_field(
    domain=domain_fresh,
    api_key=api_key_fresh,
    field_id=151001231887,
    new_points=assets_name)

#Actualizando Connecteam
if not add_new_options(API_KEY, assets_name):
    raise SystemExit('Connecteam quedó incompleto. Puede ejecutar el script de nuevo: no duplica lo ya cargado.')
    




