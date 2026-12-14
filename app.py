"""Dashboard Final 1: lectura de resultados, sin entrenamiento."""
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title='Reposición de medicamentos | Final 1', layout='wide')
ROOT = Path(__file__).resolve().parent
R = ROOT / 'resultados'
D = ROOT / 'examen_final_estudiantes'
BLUE, GREEN, ORANGE = '#2563a6', '#27836e', '#d99a31'

@st.cache_data(show_spinner=False)
def read_csv(path, modified):
    return pd.read_csv(path)

def load(name, folder=R):
    path = folder / (name + '.csv')
    if not path.is_file():
        st.error(f'No se encuentra {path}. Verifica la estructura de Final 1.')
        st.stop()
    return read_csv(str(path), path.stat().st_mtime_ns)

def num(x, decimals=2):
    return f'{x:,.{decimals}f}'.translate(str.maketrans(',.', '.,'))

MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']
MESES_COMPLETOS = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']

def mes_label(value, completo=False):
    d = pd.Timestamp(value)
    return f'{(MESES_COMPLETOS if completo else MESES)[d.month-1]} {d.year}'

def money(x): return '$' + num(x)
def pct(x): return num(x) + ' %'

def metrics(items):
    for c, (label, value) in zip(st.columns(len(items)), items):
        c.metric(label, value)

def table(df, height=None):
    kwargs = {} if height is None else {'height': height}
    st.dataframe(df, hide_index=True, use_container_width=True, **kwargs)

def chart(fig, height=340):
    fig.update_layout(height=height, margin=dict(l=10,r=15,t=15,b=15), legend_title_text='', font_size=13)
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar':False})

def note(text):
    st.markdown('**Interpretación:** ' + text)

def answer(q, text):
    with st.expander(q): st.markdown(text)

st.sidebar.title('Examen final · V2')
page = st.sidebar.radio('Secciones', ['Inicio','Datos y validación','1 · Modelos','2 · Horizontes','3 · Factor único','4 · Política por producto','Pedido final','Defensa'])
st.sidebar.caption('Corte final: septiembre de 2025')
if st.sidebar.button('Actualizar archivos'):
    st.cache_data.clear()

# Solo se cargan las tablas necesarias para la sección elegida.
if page == 'Inicio':
    st.title('Reposición de medicamentos')
    st.caption('Pronóstico de demanda y decisión de compra · Final 1')
    s = load('resumen_pedido_final').set_index('Indicador')['Resultado']
    p = load('comparacion_politicas').set_index('Politica')
    d = p.loc['Diferenciada']; e = p.loc['Única equivalente']
    metrics([('Series',num(s['Series solicitadas'],0)),('Unidades a pedir',num(s['Unidades a pedir'])),('Inversión final',money(s['Inversión total']))])
    metrics([('Servicio histórico',pct(d.Nivel_servicio)),('Unidades atendidas',pct(d.Unidades_atendidas_pct)),('Ahorro a igual servicio',money(e.Capital_parado-d.Capital_parado))])
    a,b=st.columns(2)
    with a:
        st.subheader('Modelos seleccionados')
        table(load('modelos_ganadores')[['Modelo','Horizonte','WAPE','Sesgo']].round(2))
        st.caption('WAPE y sesgo expresados en porcentajes.')
    with b:
        st.subheader('Inversión por mes cubierto')
        h=load('pedido_por_horizonte').sort_values('fecha_objetivo'); h['Mes']=h.fecha_objetivo.map(lambda x:mes_label(x,True)); h['Etiqueta']=h.Inversion.map(money)
        fig=px.bar(h,x='Mes',y='Inversion',text='Etiqueta',color_discrete_sequence=[BLUE],labels={'Inversion':'USD'})
        fig.update_traces(textposition='outside',cliponaxis=False); fig.update_xaxes(type='category'); fig.update_yaxes(range=[0,h.Inversion.max()*1.22]); chart(fig,270)
    note('La política diferenciada mejora la eficiencia del capital frente a una política uniforme de igual servicio histórico. El servicio futuro aún no se conoce.')

elif page == 'Datos y validación':
    st.title('Datos y validación temporal')
    v=load('ventas_mensuales',D); keys=['sucursal','producto']; n=v[keys].drop_duplicates().shape[0]; months=v.periodo.nunique()
    metrics([('Registros',num(len(v),0)),('Series históricas',num(n,0)),('Meses',str(months)),('Cobertura',pct(len(v)/(n*months)*100))])
    m=v.groupby('periodo',as_index=False).agg(Unidades=('cantidad','sum'),Series=('cantidad','size'))
    m['Demanda promedio']=m.Unidades/m.Series
    m['Mes']=m.periodo.map(mes_label)
    choice=st.radio('Indicador mensual',['Unidades','Series','Demanda promedio'],horizontal=True)
    fig=px.line(m,x='Mes',y=choice,markers=True,color_discrete_sequence=[BLUE],labels={'Demanda promedio':'Unidades por serie observada'})
    fig.update_xaxes(type='category',tickangle=-35); chart(fig)
    if choice=='Demanda promedio': st.caption('Unidades vendidas divididas por las series con registro de cada mes.')
    with st.expander('Calidad y variabilidad'):
        cv=v.groupby(keys).cantidad.agg(['count','mean','std']); cv=cv[cv['count']>=6]; cv=cv['std']/cv['mean']*100
        st.write(f'Nulos: {v.isna().sum().sum()} · Duplicados completos: {v.duplicated().sum()} · Meses sin fila: {n*months-len(v):,}.')
        st.write('Un mes sin fila se conserva como información desconocida, no como venta cero.')
        chart(px.box(v,x='producto',y='cantidad',color_discrete_sequence=[BLUE]))
        st.write(f'CV global: {pct(v.cantidad.std()/v.cantidad.mean()*100)}. CV mediano por serie con al menos 6 registros: {pct(cv.median())}.')
    answer('¿Cómo se evitó utilizar el futuro?','Cinco cortes: marzo a julio de 2025. Los objetivos del entrenamiento no superan el corte; se evalúa el mes cubierto. Se requieren al menos tres meses registrados de los últimos seis y demanda observada en el objetivo. Corte final: septiembre de 2025.')

elif page == '1 · Modelos':
    st.title('1. ¿Qué modelo pronostica mejor?')
    m=load('comparacion_modelos'); h=st.radio('Horizonte',[1,2],horizontal=True,format_func=lambda x:f'h = {x}')
    t=m[m.Horizonte==h].sort_values('WAPE'); best=t.iloc[0]; naive=t[t.Modelo=='Naive'].iloc[0]
    metrics([('Ganador',best.Modelo),('WAPE',pct(best.WAPE)),('Sesgo',pct(best.Sesgo)),('Mejora vs. Naive',pct((naive.WAPE-best.WAPE)/naive.WAPE*100))])
    t=t.assign(Color=np.where(t.Modelo==best.Modelo,'Ganador','Otros'))
    t['Etiqueta']=t.WAPE.map(pct)
    fig=px.bar(t.sort_values('WAPE',ascending=False),x='WAPE',y='Modelo',orientation='h',color='Color',text='Etiqueta',color_discrete_map={'Ganador':GREEN,'Otros':BLUE},labels={'WAPE':'WAPE (%)'})
    fig.update_yaxes(categoryorder='array',categoryarray=t.sort_values('WAPE',ascending=False).Modelo.tolist()); fig.update_traces(textposition='outside',cliponaxis=False); fig.update_xaxes(range=[0,t.WAPE.max()*1.22]); chart(fig,420)
    note('Menor WAPE significa menor error absoluto agregado. El sesgo negativo indica subestimación neta. Los ganadores cambian según el horizonte.')
    with st.expander('1.1 · Tabla completa de WAPE y sesgo'):
        wide=m.pivot(index='Modelo',columns='Horizonte',values=['WAPE','Sesgo']); wide.columns=[f'{a} h{int(b)} (%)' for a,b in wide.columns]; table(wide.sort_values(f'WAPE h{h} (%)').reset_index().round(4))
    answer('1.2 y 1.3 · ¿Por qué no siempre gana el modelo complejo?','La mejora frente a Naive se muestra arriba. La mediana del CV por serie fue 33,38 %, frente al CV global de 103,66 %. La mediana de autocorrelación individual a un mes fue 0,2515; a doce meses, 0,1355. Hay heterogeneidad y una señal temporal limitada. Extra Trees gana h1, XGBoost h2; MLP no supera a los ganadores. Son resultados empíricos, no una prueba causal.')
    answer('1.4 · Variables disponibles al corte','Cantidades actuales e históricas; rezagos 1, 2, 3, 6 y 12; medias móviles 3, 6 y 12; media, desviación y CV históricos; meses históricos y recientes; indicador de registro; sucursal, producto, región, categoría, laboratorio, días de entrega, mes de corte y mes objetivo. Este último se conoce por el calendario y plazo de entrega. No se utiliza demanda futura como predictor.')

elif page == '2 · Horizontes':
    st.title('2. ¿Qué mes debe cubrir el pedido?')
    h=load('pedido_por_horizonte'); t=load('comparacion_horizontes'); bad=t.iloc[0]; good=t.iloc[1]
    metrics([('Series h1',num(h.loc[h.h==1,'Series'].sum(),0)),('Series h2',num(h.loc[h.h==2,'Series'].sum(),0)),('Reducción WAPE',num(bad.WAPE-good.WAPE,4)+' pp')])
    t['Etiqueta']=t.WAPE.map(pct)
    fig=px.bar(t,x='Escenario',y='WAPE',color='Escenario',text='Etiqueta',color_discrete_sequence=[ORANGE,GREEN],labels={'WAPE':'WAPE (%)'}); fig.update_traces(textposition='outside'); fig.update_yaxes(range=[0,t.WAPE.max()*1.20]); fig.update_layout(showlegend=False); chart(fig,290)
    note(f'El sesgo cambia de {pct(bad.Sesgo)} a {pct(good.Sesgo)} en las mismas {int(good.Observaciones):,} observaciones de h2. Se comparan estrategias con XGBoost.')
    lab=load('laboratorios_entrega',D); lab['h']=np.ceil(lab.dias_entrega/30).astype(int)
    selected=st.selectbox('Simular laboratorio',lab.laboratorio); row=lab[lab.laboratorio==selected].iloc[0]
    st.write(f'**{int(row.dias_entrega)} días → h = {row.h} → {"octubre" if row.h==1 else "noviembre"} de 2025.**')
    with st.expander('2.1 y 2.2 · Tabla de laboratorios y series'): table(lab); table(h[['h','fecha_objetivo','Series','modelo']])
    answer('2.4 · ¿Qué implica una entrega más lenta?','El mes cubierto está más lejos del corte y puede ser más difícil de estimar. El factor de protección debe contrastarse con errores históricos y costos; no se aumenta automáticamente solo por el plazo.')

elif page == '3 · Factor único':
    st.title('3. ¿Cuánto pedir sobre el pronóstico?')
    p=load('politica_factor_unico').sort_values('k'); k=st.slider('Factor k · Q = k × F',0.8,3.0,1.5,0.1); r=p.loc[(p.k-k).abs().idxmin()]
    metrics([('Servicio',pct(r.Nivel_servicio)),('Unidades atendidas',pct(r.Unidades_atendidas_pct)),('Capital parado',money(r.Capital_parado))])
    fig=px.line(p,x='Nivel_servicio',y='Capital_parado',markers=True,hover_data=['k'],labels={'Nivel_servicio':'Pedidos sin faltante (%)','Capital_parado':'Capital parado (USD)'},color_discrete_sequence=[BLUE]); fig.add_scatter(x=[r.Nivel_servicio],y=[r.Capital_parado],mode='markers',marker=dict(size=13,color=ORANGE),name='Factor elegido'); fig.add_vline(x=90,line_dash='dash',line_color=ORANGE,annotation_text='Meta 90 %',annotation_position='top left'); fig.add_vline(x=95,line_dash='dash',line_color=GREEN,annotation_text='Meta 95 %',annotation_position='top right'); chart(fig)
    a=p[p.Nivel_servicio>=90].iloc[0]; b=p[p.Nivel_servicio>=95].iloc[0]
    note(f'Para superar 90 % se requiere k={a.k:.1f}; para superar 95 %, k={b.k:.1f}. La segunda meta exige {money(b.Capital_parado-a.Capital_parado)} adicionales ({pct((b.Capital_parado/a.Capital_parado-1)*100)}).')
    with st.expander('3.1 · Tabla de los 23 factores'): table(p[['k','Nivel_servicio','Unidades_atendidas_pct','Capital_parado']].round(4))
    answer('3.4 · ¿Se puede alcanzar 100 %?','En general, un pronóstico cero con demanda positiva impide cubrirla con cualquier factor. En esta muestra no hubo tales casos; el mayor cociente D/F fue 4,522575. Un factor de 4,5226 cubre históricamente todas las observaciones, fuera del rango exigido y sin garantía futura.')
    answer('3.5 · ¿Por qué k = 1,5?','Es el menor factor evaluado que alcanza 90 % de servicio. Pedir poco genera faltantes; pedir demasiado inmoviliza capital. Servicio significa pedidos completos, mientras que unidades atendidas mide volumen satisfecho.')

elif page == '4 · Política por producto':
    st.title('4. ¿Cómo reducir el capital parado?')
    p=load('comparacion_politicas'); e=p[p.Politica=='Única equivalente'].iloc[0]; d=p[p.Politica=='Diferenciada'].iloc[0]; saving=e.Capital_parado-d.Capital_parado
    metrics([('Servicio equivalente histórico',pct(d.Nivel_servicio)),('Ahorro equivalente',money(saving)),('Reducción',pct(saving/e.Capital_parado*100))])
    p['Etiqueta']=p.apply(lambda r: money(r.Capital_parado)+'<br>Servicio: '+pct(r.Nivel_servicio),axis=1)
    fig=px.bar(p,x='Politica',y='Capital_parado',color='Politica',text='Etiqueta',color_discrete_sequence=[BLUE,ORANGE,GREEN],hover_data=['Nivel_servicio','Unidades_atendidas_pct'],labels={'Capital_parado':'Capital parado (USD)','Politica':'Política'}); fig.update_traces(textposition='outside',cliponaxis=False); fig.update_yaxes(range=[0,p.Capital_parado.max()*1.28]); fig.update_layout(showlegend=False); chart(fig,330)
    note('La referencia k=1,5 tiene menor servicio. El ahorro se mide contra la política única equivalente, no contra esa referencia. Es una simulación histórica.')
    f=load('factores_producto'); selected=st.selectbox('Consultar factor de un producto',f.producto); row=f[f.producto==selected].iloc[0]
    metrics([('Factor final',num(row.k_final,1)),('Costo unitario',money(row.costo_unitario)),('Categoría',row.categoria)])
    with st.expander('4.1 · Factores de los 17 productos y regla'):
        table(f[['producto','categoria','Nivel_costo','costo_unitario','k_90','k_final']].round(4)); st.write('Percentil 90 de D/F por producto, redondeado hacia arriba a una décima. Se evaluaron 64 ajustes por terciles de costo, con al menos tres factores, servicio global mínimo de referencia y caída máxima por categoría de 2 pp. Se eligió el menor capital entre los escenarios admisibles.')
    with st.expander('4.2 · Comparación exacta y servicio por categoría'):
        table(p[['Politica','k','Nivel_servicio','Unidades_atendidas_pct','Capital_parado']].round(4)); table(load('servicio_categorias').round(2))
    answer('4.3 · Memorando al gerente','Recomendamos estimar las necesidades según el mes de entrega y comprar cantidades adicionales diferenciadas por medicamento. La simulación obtuvo 95,52 % de pedidos completos y $1.066.744,20 de capital sobrante acumulado; frente a una compra uniforme de igual servicio, ahorra $121.562,12. La demanda futura puede variar y conviene revisar periódicamente la política.')

elif page == 'Pedido final':
    st.title('Pedido final · septiembre de 2025')
    p=load('pedido_final_detallado'); c1,c2,c3=st.columns(3)
    with c1: h=st.selectbox('Horizonte',['Todos',1,2])
    with c2: prod=st.selectbox('Producto',['Todos']+sorted(p.producto.unique()))
    with c3: suc=st.selectbox('Sucursal',['Todas']+sorted(p.sucursal.unique()))
    t=p.copy()
    if h!='Todos': t=t[t.h==h]
    if prod!='Todos': t=t[t.producto==prod]
    if suc!='Todas': t=t[t.sucursal==suc]
    metrics([('Series filtradas',num(len(t),0)),('Pronóstico',num(t.pronostico.sum())),('Pedido',num(t.unidades_a_pedir.sum())),('Inversión',money(t.inversion.sum()))])
    nombres={'producto':'Producto','laboratorio':'Laboratorio','fecha_objetivo':'Mes cubierto'}
    group=st.radio('Agrupar inversión por',list(nombres),format_func=nombres.get,horizontal=True)
    g=t.groupby(group,as_index=False).inversion.sum().sort_values('inversion',ascending=False)
    if group=='fecha_objetivo':
        g=g.sort_values(group); g[group]=g[group].map(lambda x:mes_label(x,True))
    fig=px.bar(g,x=group,y='inversion',color_discrete_sequence=[BLUE],labels={'inversion':'Inversión (USD)',group:nombres[group]}); fig.update_xaxes(type='category'); chart(fig)
    with st.expander('Detalle de las series filtradas'): table(t[['sucursal','producto','fecha_objetivo','modelo','pronostico','k_producto','unidades_a_pedir','inversion']].round(2),360)
    file=R/'pedidos.csv'; csv=load('pedidos'); valid=(len(csv)==1700 and list(csv.columns)==['sucursal','producto','unidades_a_pedir'] and csv.notna().all().all() and not csv.duplicated(['sucursal','producto']).any() and np.isfinite(csv.unidades_a_pedir).all() and (csv.unidades_a_pedir>=0).all())
    if valid: st.success('CSV completo: 1.700 filas, tres columnas, sin nulos, duplicados ni negativos.')
    else: st.error('El CSV no supera los controles de estructura.')
    st.download_button('Descargar pedidos.csv completo',file.read_bytes(),file_name='pedidos.csv',mime='text/csv')
    st.caption('La inversión no es capital parado. No se conocen las ventas reales de octubre y noviembre.')

else:
    st.title('Defensa oral')
    st.caption('Selecciona un tema y practica antes de desplegar las respuestas.')
    groups={
      'Modelos':[('¿Qué modelos ganaron?','Extra Trees h1 (25,2414 % WAPE) y XGBoost h2 (24,8680 %).'),('¿Qué mide WAPE y qué mide sesgo?','WAPE = suma de errores absolutos / demanda total. Sesgo = pronóstico total / demanda total − 1. Ambos se expresan en porcentaje.'),('¿Qué familias se probaron?','Referencias simples, suavizado, Ridge lineal, ensambles de árboles y MLP neuronal. Once alternativas, diez algoritmos al contar ambas medias móviles como uno.')],
      'Horizontes':[('¿Por qué h2?','Con meses de 30 días, h = techo(días de entrega/30). Un plazo de 45 días cubre el segundo mes.'),('¿Qué pasa si uso el mes incorrecto?','WAPE 25,5855 % frente a 24,8680 % al pronosticar el mes cubierto.')],
      'Compras':[('¿Qué diferencia servicio de unidades atendidas?','Servicio cuenta pedidos completos; unidades atendidas mide volumen total satisfecho.'),('¿Por qué k=1,5 y no k=3?','Supera 90 % de servicio con menor capital parado que factores mayores.'),('¿Cómo se calculan los factores diferenciados?','Percentil 90 histórico de D/F, ajustes por costo y control de servicio por categoría. Se evaluaron 64 escenarios.'),('¿Cuál fue el ahorro?','$121.562,12 (10,23 %) frente a una política única de igual servicio de 95,5175 %. No es ahorro futuro garantizado.')],
      'Pedido y límites':[('¿Qué se entrega?','1.700 combinaciones de sucursal y producto, 49.339,92 unidades y $547.659,12 de inversión.'),('¿Qué limitaciones existen?','La selección de modelos y políticas utiliza validación histórica; no es una prueba independiente. No conocemos demanda futura. La ejecución integral desde un kernel nuevo sigue pendiente.')]
    }
    groups['Modelos'] += [('¿Por qué Extra Trees y XGBoost?','Obtuvieron el menor WAPE en sus respectivos horizontes. Extra Trees combina árboles aleatorizados; XGBoost ajusta árboles secuencialmente para reducir errores.'),('¿Por qué no usamos una división aleatoria?','Porque una serie temporal exige respetar el orden cronológico. Cada entrenamiento utiliza objetivos conocidos al corte.'),('¿Qué significa el sesgo negativo?','La suma de los pronósticos es menor que la demanda observada. No significa que todas las predicciones sean inferiores.')]
    groups['Horizontes'] += [('¿Por qué hay 11 laboratorios pero solo dos horizontes?','Siete entregan hasta 30 días y cuatro entre 31 y 60 días. El horizonte depende del plazo, no del número de laboratorios.')]
    groups['Compras'] += [('¿Es posible llegar al 100 %?','Históricamente sí con k cercano a 4,5226, porque no hubo pronósticos cero con demanda positiva. No garantiza el servicio futuro.'),('¿Por qué comparar políticas a igual servicio?','Para aislar la diferencia de capital parado sin confundirla con una reducción del nivel de servicio.')]
    groups['Pedido y límites'] += [('¿Por qué 1.700 y no 1.780 series?','El archivo de series solicitadas define el universo del pedido; las 1.780 series corresponden al historial.'),('¿Inversión y capital parado son iguales?','No. La inversión paga todas las unidades pedidas; el capital parado valora únicamente el sobrante tras atender la demanda.')]
    topic=st.radio('Tema',list(groups),horizontal=True)
    for q,a in groups[topic]: answer(q,a)
