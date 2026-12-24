import xmlrpc.client
import pandas as pd
import os
import re
import ssl


def new_asset(assets,  url, db, username, password):
    """
    Crea los puntos en Odoo y retorna los nombres de los que quedaron disponibles:
    los creados y los que ya existían con el mismo nombre e ID.

    Si el nombre o el ID ya lo usa otro punto, se informa y no se crea.

    Cada asset es [nombre, id, coordenadas, frecuencia, unidad]. Odoo exige una
    frecuencia mayor a 0; la unidad es 'day', 'week', 'month' o 'year'.
    """
    available = []
    
    #Inicio de sesión
    try: 
        common = xmlrpc.client.ServerProxy('{}/xmlrpc/2/common'.format(url))
        uid = common.authenticate(db, username, password, {})
    except Exception as e:
        print(f"Error en el inicio de sesión desde la API: {e}")
        
    #Inicialización del endpoint
    try:
        models = xmlrpc.client.ServerProxy('{}/xmlrpc/2/object'.format(url))
    except Exception as e:
        print(f"Error en la inicialización del endpoint: {e}")


    for asset in assets:
        try:
            existing = models.execute_kw(db, uid, password, 'x_maintenance_location', 'search_read',
                [['|', ['x_name', '=', asset[0]], ['x_studio_asset_id_1', '=', asset[1]]]],
                {'fields': ['x_name', 'x_studio_asset_id_1']})

            if existing:
                if all(e['x_name'] == asset[0] and e['x_studio_asset_id_1'] == asset[1] for e in existing):
                    available.append(asset[0])
                    print(f'Ya existía en Odoo, no se modifica: {asset[0]}')
                else:
                    print(f'Conflicto en Odoo, no se crea {asset[0]} (ID {asset[1]}). Ya existe:')
                    for e in existing:
                        print(f"   - {e['x_name']} (ID {e['x_studio_asset_id_1']})")
                continue

            asset_data = {
                'x_name': asset[0],
                'x_studio_asset_id_1': asset[1],
                'x_studio_frequency_value': asset[3],
                'x_studio_frequency_unit': asset[4],
            }

            # Sin coordenadas no se genera el enlace: quedaría roto
            if asset[2]:
                asset_data['x_studio_char_field_M8G1K'] = asset[2]
                asset_data['x_studio_ubicacin'] = f'https://www.google.com/maps/place/{asset[2]}'

            asset_id = models.execute_kw(db, uid, password, 'x_maintenance_location', 'create', [asset_data])
            available.append(asset[0])
            print(f'Creado en Odoo: {asset[0]}')


        except Exception as e:
            print(f"Error en la creación de {asset[0]} en Odoo: {e}")

    return available


