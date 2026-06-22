def linea_especial(linea):
    me_al = int(linea[2:8])
    me_mz = int(linea[8:14])
    me_u = int(linea[14:20])

    return me_al,me_mz,me_u

def procesar_linea(linea):
    nombre = linea [0:25]
    icd10 = linea[25:31]
    monto = int(linea[31:39])  #Montos por linea

    if len(linea) == 40:
        x = linea[39]
    else:
        x = ""

    return nombre,icd10, monto, x

def procesar_letras(linea, icd10):
    tratamientos_a, tratamientos_b, tratamientos_c, tratamientos_e, tratamientos_p = 0, 0, 0, 0, 0
    letra = icd10[0]

    if letra == "A" :
        tratamientos_a = 1
    elif letra == "B" :
        tratamientos_b = 1
    elif letra == "C" :
        tratamientos_c = 1
    elif letra == "E" :
        tratamientos_e = 1
    elif letra == "P" :
        tratamientos_p = 1

    return tratamientos_a, tratamientos_b, tratamientos_c, tratamientos_e, tratamientos_p

def procesar_monto_agregado(icd10, monto, me_al,me_mz, me_u, x):
    porcen_al = 0
    porcen_mz = 0
    porcen_u = 0
    porcentaje = int(icd10[4:])

    if "A" <= icd10[0] <= "L":
        monto_al = monto + me_al
        porcen_al = monto_al + ((monto_al * porcentaje) / 100)
        if x == "X":
            porcen_al = porcen_al + ((porcen_al * 5) / 100)
    elif "M" <= icd10[0] <= "Z" and icd10[0] != "U":
        monto_mz = monto + me_mz
        porcen_mz = monto_mz + ((monto_mz * porcentaje) / 100)
        if x == "X":
            porcen_mz = porcen_mz + ((porcen_mz * 5) / 100)
    elif icd10[0] == "U"  :
        monto_u = monto + me_u
        porcen_u = monto_u + ((monto_u * porcentaje) / 100)
        if x == "X":
            porcen_u = porcen_u + ((porcen_u * 5) / 100)

    return porcen_al, porcen_mz, porcen_u

def procesar_importe_capitulo_xix(icd10, monto_total):
    contador_st = 0
    importe_st = 0

    if icd10[0] == "S" or icd10[0] == "T":
        contador_st = 1
        importe_st = monto_total

    return importe_st, contador_st

def monto_x(linea, monto_total, promedio_total):
    cont_x = 0
    mayor_promedio = 0

    if len(linea) == 40 and linea[39] == "X":
        cont_x = 1
        if monto_total > promedio_total:
            mayor_promedio = 1

    return cont_x, mayor_promedio

def principal():
    leer = open("tratamientos.txt")
    tratamientos, tratamientos_a, tratamientos_b, tratamientos_c, tratamientos_e, tratamientos_p = 0, 0, 0, 0, 0, 0
    me_al, me_mz, me_u = 0, 0, 0
    monto_total, sumatoria_montos = 0, 0
    total_importe_st, cont_st = 0, 0
    el_mayor = 0
    paciente_mayor = ""
    mayor = False
    sumatoria_x, total_x = 0, 0


    for linea in leer:
        if linea[-1] == "\n":
            linea = linea[:-1]
        if linea[0] == "#":
            me_al,me_mz, me_u = linea_especial(linea)
        else:
            #Lineas
            nombre, icd10, monto, x = procesar_linea(linea)
            tratamientos += 1

            #Cantidad de tratamientos según letras: a,b,c,e,p
            a, b, c, e, p = procesar_letras(linea, icd10)
            tratamientos_a += a
            tratamientos_b += b
            tratamientos_c += c
            tratamientos_e += e
            tratamientos_p += p

            #Monto de acuerdo a las letras y total de todos los montos
            monto_al, monto_mz, monto_u = procesar_monto_agregado(icd10, monto, me_al,me_mz, me_u, x)
            monto_total = monto_al + monto_mz + monto_u
            sumatoria_montos += monto_total

            #Importe capitulo XIX
            importes_st, contador_st = procesar_importe_capitulo_xix(icd10, monto_total)
            total_importe_st += importes_st
            cont_st += contador_st

            #Mayor
            if icd10[0] != "U":
                if mayor == False:
                    el_mayor = monto_total
                    paciente_mayor = nombre
                    mayor = True
                elif mayor == True and monto_total > el_mayor:
                    el_mayor = monto_total
                    paciente_mayor = nombre

    #Promedio capitulo XIX
    promedio_st = round(total_importe_st / cont_st, 2)

    #Promedio de todos lo tratamientos
    promedio_total = round(sumatoria_montos / tratamientos, 2)


    leer = open("tratamientos.txt") #Volver a leer el archivo para completa r10

    for linea in leer:
        if linea[-1] == "\n":
            linea = linea[:-1]
        if linea[0] == "#":
            me_al, me_mz, me_u = linea_especial(linea)
        else:
            # Lineas
            nombre, icd10, monto, x = procesar_linea(linea)

            # Monto total de nuevo
            monto_al, monto_mz, monto_u = procesar_monto_agregado(icd10, monto, me_al, me_mz, me_u, x)
            monto_total = monto_al + monto_mz + monto_u

            # Monto total X
            cont_x, mayor_promedio = monto_x(linea, monto_total, promedio_total)
            total_x += cont_x
            sumatoria_x += mayor_promedio

    # Porcentaje de montos de alta complejidad que son mayores a promedio_total
    porcentaje_x = int((sumatoria_x * 100) / total_x)


    print('(r1) - Cantidad de tratamientos cargados:', tratamientos)
    print('(r2) - Cantidad de tratamientos "A":', tratamientos_a)
    print('(r3) - Cantidad de tratamientos "B":', tratamientos_b)
    print('(r4) - Cantidad de tratamientos "C":', tratamientos_c)
    print('(r5) - Cantidad de tratamientos "E":', tratamientos_e)
    print('(r6) - Cantidad de tratamientos "P":', tratamientos_p)
    print('(r7) – Importe final promedio (capítulo 19):', promedio_st)
    print('(r8) – Paciente (no tipo "U") que pagó el mayor importe final:', paciente_mayor)
    print('(r9) - Mayor importe pagado por ese paciente):', el_mayor)
    print('(r10)- Porcentaje de tratamientos de alta complejidad con coste mayor al promedio:', porcentaje_x)

principal()



