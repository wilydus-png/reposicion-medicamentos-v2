# Reposición inteligente de medicamentos

## Examen final — Aprendizaje de Máquinas

Yachay Tech University

Proyecto de pronóstico de demanda y optimización
de la reposición de medicamentos mediante técnicas
estadísticas y aprendizaje de máquinas.

## Dashboard interactivo

[Acceder a la aplicación Streamlit](https://reposicion-medicamentos-v2.streamlit.app)

## 1. Objetivo del proyecto

Desarrollar una estrategia de reposición de medicamentos
que permita estimar la demanda futura, considerar los
tiempos de entrega de los laboratorios y optimizar
la inversión en inventarios, manteniendo un adecuado
nivel de servicio.

## 2. Descripción de los datos

| Indicador | Cantidad |
|---|---:|
| Registros históricos | 33.768 |
| Series históricas | 1.780 |
| Series solicitadas | 1.700 |
| Meses de información | 21 |
| Sucursales históricas | 150 |
| Sucursales del pedido final | 143 |
| Productos | 17 |
| Laboratorios | 11 |
| Categorías | 8 |
| Regiones | 2 |
| Cobertura temporal | 90,34 % |

Periodo histórico: enero de 2024 a septiembre de 2025.

## 3. Metodología

1. Exploración y validación de datos.
2. Análisis de distribución y valores atípicos.
3. Análisis de variabilidad y cobertura temporal.
4. Evaluación de estacionalidad y autocorrelación.
5. Ingeniería de variables predictivas.
6. Validación mediante cortes temporales.
7. Comparación de modelos predictivos.
8. Determinación de horizontes de pronóstico.
9. Evaluación del factor único de reposición.
10. Optimización mediante factores diferenciados.
11. Generación y validación del pedido final.

## 4. Modelos evaluados

Se evaluaron once alternativas predictivas:

- Naive.
- Naive estacional.
- Media móvil de 3 meses.
- Media móvil de 6 meses.
- Suavizado exponencial.
- Regresión Ridge.
- Random Forest.
- Extra Trees.
- Hist Gradient Boosting.
- XGBoost.
- MLP Regressor.

## 5. Modelos seleccionados

| Horizonte | Modelo | WAPE | Sesgo |
|---|---|---:|---:|
| 1 mes | Extra Trees | 25,2414 % | -0,2295 % |
| 2 meses | XGBoost | 24,8680 % | -0,9530 % |

La selección se realizó considerando el menor
WAPE obtenido durante la validación temporal.

## 6. Política de reposición

La cantidad a solicitar se determina mediante:

Q = k × F

Donde:

- Q: cantidad a pedir.
- k: factor de reposición.
- F: demanda pronosticada.

Se evaluaron 23 factores únicos entre 0,8 y 3,0,
además de una política diferenciada por producto.

## 7. Resultados financieros

| Indicador | Resultado |
|---|---:|
| Nivel de servicio histórico | 95,52 % |
| Unidades atendidas | 99,24 % |
| Capital parado con política única equivalente | $1.188.306,32 |
| Capital parado con política diferenciada | $1.066.744,20 |
| Ahorro equivalente | $121.562,12 |
| Reducción del capital parado | 10,23 % |

La política diferenciada permite reducir el capital
parado frente a una política uniforme con el mismo
nivel de servicio histórico.

## 8. Pedido definitivo

| Indicador | Resultado |
|---|---:|
| Series solicitadas | 1.700 |
| Demanda pronosticada | 28.418,92 |
| Unidades a pedir | 49.339,92 |
| Unidades adicionales | 20.921,00 |
| Inversión total | $547.659,12 |

El archivo pedidos.csv contiene exactamente
1.700 filas y tres columnas:

- sucursal
- producto
- unidades_a_pedir

## 9. Funcionalidades del dashboard

- Resumen ejecutivo.
- Exploración y validación de datos.
- Comparación de modelos predictivos.
- Simulación de horizontes por laboratorio.
- Simulador del factor único de reposición.
- Comparación de políticas de compra.
- Consulta y descarga del pedido final.
- Preguntas y respuestas para la defensa oral.

## 10. Tecnologías utilizadas

- Python.
- Jupyter Notebook.
- Visual Studio Code.
- Pandas.
- NumPy.
- Scikit-learn.
- XGBoost.
- Matplotlib.
- Seaborn.
- Plotly.
- Streamlit.
- GitHub.

## 11. Estructura del repositorio

```text
reposicion-medicamentos-v2/
├── app.py
├── requirements.txt
├── README.md
├── examen_final_estudiantes/
│   ├── ventas_mensuales.csv
│   ├── costos_productos.csv
│   ├── laboratorios_entrega.csv
│   └── series_a_pedir.csv
└── resultados/
    ├── pedidos.csv
    └── archivos complementarios CSV
```

## 12. Ejecución local

Clonar el repositorio:

```bash
git clone https://github.com/wilydus-png/reposicion-medicamentos-v2.git
```

Ingresar a la carpeta:

```bash
cd reposicion-medicamentos-v2
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

Ejecutar la aplicación:

```bash
python -m streamlit run app.py
```

El dashboard utiliza resultados previamente
calculados, por lo que no requiere entrenar
nuevamente los modelos.

## 13. Limitaciones

Los resultados de servicio y ahorro corresponden
a simulaciones históricas y no garantizan el mismo
desempeño en periodos futuros.

Las ventas históricas se utilizan como aproximación
de la demanda. No se dispone de información suficiente
sobre ventas perdidas, inventarios reales o caducidad.

La selección de modelos y factores se realizó sobre
los periodos de validación, por lo que se recomienda
una evaluación posterior con datos independientes.

Este repositorio permite reproducir la visualización
de los resultados, no el entrenamiento completo
de los modelos.

---

Proyecto desarrollado con fines académicos.
