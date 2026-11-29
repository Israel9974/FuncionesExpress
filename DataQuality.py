
##############################################################################################
#
# PROCEDIMIENTO: Aseguramiento de la Calidad del Dato
# @copyright Israel Cornejo (CICZ)
# FECHA  USUARIO DESCRIPCION:     
#
##############################################################################################

import pandas as pd
import numpy as np
from openpyxl.styles import PatternFill

#CONTADOR DE MISSING VALUES
nul = pd.DataFrame()

def control_nulos(cicz, nombreBD_1, nombreTabla_1):
    global nul
    missing = cicz.isna().sum()
    #if missing[missing > 0].shape[0]==0:
    #    print('¡No se han detectado columnas con missing values!')
    #else: 
    nulos = pd.DataFrame(missing[missing >= 0])
    nulos= nulos.rename(columns={0 : 'N° de Nulos'})
    nulos['%Nulos'] = (nulos['N° de Nulos']/len(cicz))
    nulos = nulos.reset_index()
    nulos = nulos.rename(columns={'index':'Nombre de variable en tabla'})

        
    nulos['Base de Datos'] = nombreBD_1
    nulos['Tabla'] = nombreTabla_1
    nulos['Nombre de variable'] = nulos['Nombre de variable en tabla']
    nulos['N° de no Nulos'] = len(cicz)-nulos['N° de Nulos']
    nulos['% No Nulos'] = nulos['N° de no Nulos'] /len(cicz)
    nulos['N° Total'] = len(cicz)
    nulos['Observaciones'] = ''
    nulos['Descripción'] = ''
    nulos = nulos.sort_values('N° de Nulos', ascending=False).reset_index()
    nulos['N°'] = ''
        
        
    ControlNulos = nulos[[  'N°',
                                'Base de Datos', 
                                'Tabla', 'Nombre de variable en tabla', 	
                                'Nombre de variable', 'Descripción', 
                                'N° de Nulos', 'N° de no Nulos', 
                                'N° Total', '%Nulos', 
                                '% No Nulos', 'Observaciones']]
            
    nul = pd.concat([nul, ControlNulos], ignore_index=True)

    nul.index = nul.index + 1
    nul['N°'] = nul.index

    return nul

# DETECTOR DE DUPLICADOS

dup = pd.DataFrame()

def key_duplicados(cicz, key1, key2, nombreBD_1, nombreTabla_1 ):
    global dup
    if key2 == False: 
        resultado = cicz.groupby([key1]).size().reset_index(name = 'count')
        resultado = resultado[resultado['count'] >= 2]
    else: 
        resultado = cicz.groupby([key1, key2]).size().reset_index(name = 'count')
        resultado = resultado[resultado['count'] >= 2]
        if resultado.shape[0] == 0:
           print('¡No se detectaron duplicados! ↓')
    
    duplicados = pd.DataFrame({
        'N°': '',
        'Base de Datos': [nombreBD_1],
        'Tabla': [nombreTabla_1],
        'Key1': [key1],
        'key2': [key2],
        'N° Total de Registros': [len(cicz)],
        'N° de registros duplicados': [len(resultado)],
        'Prtj. de Registros Duplicados': [len(resultado)/len(cicz)],
        'Prtj. de Registros únicos': [(len(cicz)-len(resultado)) / len(cicz)],
        'Observaciones': ['']
    }) 

    dup = pd.concat([dup, duplicados], ignore_index=True)
    dup.index = dup.index + 1
    dup['N°'] = dup.index

    return dup

# CONTROL DE VARIABLES CATEGORICAS

psi = pd.DataFrame()
def control_categoricas(df, fechas, var_cat, var_fecha, nombreBD_1, nombreTabla_1):
    global psi
    resultado_final = pd.DataFrame()
    
    for var in var_cat.columns:
        dic_resultados = {}
        for i, fecha in enumerate(fechas, start=1):
            col1 = var_cat[df[var_fecha] == fecha][var].value_counts(normalize=True)
            dic_resultados[f'M{i}'] = col1
        
        df_valores = pd.DataFrame(dic_resultados).fillna(0)
        df_valores.insert(0, 'TRAMOS - CORTES - GRUPOS - CATEGORIAS', df_valores.index)
        
        df_metadatos = pd.DataFrame({
            'N°': [''] * len(df_valores),
            'Base de Datos': [nombreBD_1] * len(df_valores),
            'Tabla': [nombreTabla_1] * len(df_valores),
            'Nombre de variable en tabla': [var] * len(df_valores),
            'Nombre de variable': [var] * len(df_valores),
            'FechaMinima': [min(fechas)] * len(df_valores)
        })
        
        df_resultado = pd.concat([df_metadatos.reset_index(drop=True), 
                                  df_valores.reset_index(drop=True)], axis=1)
        
        base = df_resultado['M1'].values
        psi_values = []
        
      
        for col in [c for c in df_resultado.columns if c.startswith('M')]:
            actual = df_resultado[col].values
            
            mask_zero = (actual == 0) | (base == 0)
            
            actual_safe = np.where(mask_zero, 1, actual)
            base_safe = np.where(mask_zero, 1, base)
            
            psi_component = (actual_safe - base_safe) * np.log(actual_safe / base_safe)
            
            psi_component[mask_zero] = 0
            
            psi_col = np.sum(psi_component)
            psi_values.append(psi_col)
        
        fila_psi = pd.DataFrame([psi_values], columns=[c for c in df_resultado.columns if c.startswith('M')])
        fila_psi['TRAMOS - CORTES - GRUPOS - CATEGORIAS'] = 'psi'
        fila_psi['N°'] = ''
        fila_psi['Base de Datos'] = nombreBD_1
        fila_psi['Tabla'] = nombreTabla_1
        fila_psi['Nombre de variable en tabla'] = 'psi'
        fila_psi['Nombre de variable'] = 'psi'
        
        df_resultado = pd.concat([df_resultado, fila_psi], ignore_index=True)
        resultado_final = pd.concat([resultado_final, df_resultado], ignore_index=True)

    psi = pd.concat([psi, resultado_final], ignore_index=True)

    return psi
    


# EXPORTAR REPORTE EXCEL

def export_excel_report(ruta_output):

    fill_verde = PatternFill(start_color='92D050', end_color='92D050', fill_type='solid')   # < 0.1
    fill_amarillo = PatternFill(start_color='FFD966', end_color='FFD966', fill_type='solid') # 0.1 - 0.25
    fill_rojo = PatternFill(start_color='FF0000', end_color='FF0000', fill_type='solid')     # ≥ 0.25
    fill_psi = PatternFill(start_color='FFCD00', end_color='FFCD00', fill_type='solid') 

    with pd.ExcelWriter(ruta_output, engine='openpyxl') as writer:
        # Exportar los DataFrames
        nul.to_excel(writer, sheet_name='NulosControl', index=False)
        dup.to_excel(writer, sheet_name='DuplicadosControl', index=False)
        psi.to_excel(writer, sheet_name='PSIControl', index=False)

        ws = writer.sheets['PSIControl']


        col_idx = None
        for i, cell in enumerate(ws[1], start=1):
            if cell.value == 'Nombre de variable en tabla':
                col_idx = i
                break

        if col_idx is not None:
            for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
                if str(row[col_idx-1].value).lower() == 'psi':
                    for cell in row:
                        cell.fill = fill_psi


        if col_idx is not None:
            for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
                # Si la fila corresponde a una línea PSI
                if str(row[col_idx - 1].value).lower() == 'psi':
                    # Buscar columnas de tipo M1, M2, etc. (valores del PSI)
                    for cell in row:
                        try:
                            val = float(cell.value)
                            if val < 0.1:
                                cell.fill = fill_verde
                            elif 0.1 <= val < 0.25:
                                cell.fill = fill_amarillo
                            elif val >= 0.25:
                                cell.fill = fill_rojo
                        except (TypeError, ValueError):
                            # Si no es un número, se ignora
                            

                            pass

