import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np

class CorpoCeleste:
    def __init__(self, tipo, massa, posicao, velocidade, cor):
        self.tipo = tipo
        self.massa = massa
        self.posicao = np.array(posicao, dtype=float)
        self.velocidade = np.array(velocidade, dtype=float)
        self.cor = cor

# Lista de corpos celestes
corpos = [
    CorpoCeleste('estrela', 2e30, [0, 0], [0, 0], 'yellow'),
    CorpoCeleste('planeta', 6e24, [1.5e11, 0], [0, 30000], 'blue'),
    CorpoCeleste('buraco negro', 5e30, [-2e11, 0], [0, -20000], 'black'),
]

G = 6.67430e-11

def atualizar_posicoes(corpos, dt):
    if not corpos:
        return
    # Encontra o corpo de maior massa
    centro = max(corpos, key=lambda c: c.massa)
    for corpo in corpos:
        if corpo is centro:
            continue
        r_vec = centro.posicao - corpo.posicao
        dist = np.linalg.norm(r_vec)
        if dist == 0:
            continue
        f = G * corpo.massa * centro.massa / dist**2
        direcao = r_vec / dist
        aceleracao = f / corpo.massa * direcao
        corpo.velocidade += aceleracao * dt
        corpo.posicao += corpo.velocidade * dt

camera = {'dragging': False, 'x0': None, 'y0': None, 'xlim': [-3e11, 3e11], 'ylim': [-3e11, 3e11]}

def desenhar_corpos(ax, corpos):
    ax.clear()
    for corpo in corpos:
        circ = Circle(corpo.posicao, 1e10 * np.log10(corpo.massa)/10, color=corpo.cor)
        ax.add_patch(circ)
        ax.text(corpo.posicao[0], corpo.posicao[1], corpo.tipo, color='white', ha='center', va='center', fontsize=8)
    ax.set_xlim(camera['xlim'])
    ax.set_ylim(camera['ylim'])
    ax.set_aspect('equal')
    ax.set_facecolor('navy')
    ax.set_title('Simulação de Sistema Estelar')

def on_press(event):
    if rodando[0] and event.inaxes == ax and event.xdata is not None and event.ydata is not None:
        camera['dragging'] = True
        camera['x0'] = event.xdata
        camera['y0'] = event.ydata

def on_release(event):
    camera['dragging'] = False
    camera['x0'] = None
    camera['y0'] = None

def on_motion(event):
    if rodando[0] and camera['dragging'] and event.inaxes == ax and event.xdata is not None and event.ydata is not None:
        dx = event.xdata - camera['x0']
        dy = event.ydata - camera['y0']
        camera['xlim'][0] -= dx
        camera['xlim'][1] -= dx
        camera['ylim'][0] -= dy
        camera['ylim'][1] -= dy
        camera['x0'] = event.xdata
        camera['y0'] = event.ydata
        desenhar_corpos(ax, corpos)
        fig.canvas.draw_idle()

def on_scroll(event):
    if event.inaxes == ax and event.xdata is not None and event.ydata is not None:
        # Zoom factor
        base_zoom = 1.2
        if event.button == 'up':
            zoom = 1/base_zoom
        elif event.button == 'down':
            zoom = base_zoom
        else:
            return
        # Centraliza o zoom no cursor
        xmid = event.xdata
        ymid = event.ydata
        xlim = camera['xlim']
        ylim = camera['ylim']
        xlim_new = [xmid + (x-xmid)*zoom for x in xlim]
        ylim_new = [ymid + (y-ymid)*zoom for y in ylim]
        camera['xlim'] = xlim_new
        camera['ylim'] = ylim_new
        desenhar_corpos(ax, corpos)
        fig.canvas.draw_idle()


fig, ax = plt.subplots(figsize=(8,8))
plt.subplots_adjust(bottom=0.12)



# Botão '+' para adicionar corpo celeste
from matplotlib.widgets import Button, TextBox
from matplotlib.animation import FuncAnimation
tipo_selecionado = ['estrela']
massa_selecionada = [2e30]
adicionando = [False]

# Botões Play/Pause
ax_play = plt.axes([0.35, 0.01, 0.08, 0.06])
ax_pause = plt.axes([0.57, 0.01, 0.08, 0.06])
btn_play = Button(ax_play, 'Play', color='lightblue', hovercolor='deepskyblue')
btn_pause = Button(ax_pause, 'Pause', color='lightcoral', hovercolor='red')

ax_plus = plt.axes([0.45, 0.01, 0.1, 0.06])
btn_plus = Button(ax_plus, '+', color='lightgreen', hovercolor='green')

# Controles de seleção (inicialmente invisíveis)
ax_tipo = plt.axes([0.1, 0.09, 0.25, 0.07], visible=False)
ax_massa = plt.axes([0.7, 0.09, 0.2, 0.07], visible=False)
btn_tipo = Button(ax_tipo, 'Tipo: Estrela', color='lightblue', hovercolor='deepskyblue')
txt_massa = TextBox(ax_massa, 'Massa (kg)', initial=str(massa_selecionada[0]))
ax_instrucao = plt.axes([0.1, 0.16, 0.8, 0.05])
ax_instrucao.set_axis_off()
ax_instrucao.text(0.5, 0.5, 'Clique no + para adicionar um corpo celeste.',
                 ha='center', va='center', fontsize=12, color='black', fontweight='bold')

def mostrar_controles(event):
    ax_tipo.set_visible(True)
    ax_massa.set_visible(True)
    ax_instrucao.clear()
    ax_instrucao.set_axis_off()
    ax_instrucao.text(0.5, 0.5, 'Escolha o tipo e a massa, depois clique na área azul para posicionar.',
                     ha='center', va='center', fontsize=12, color='black', fontweight='bold')
    fig.canvas.draw_idle()
    adicionando[0] = True

def alternar_tipo(event):
    if tipo_selecionado[0] == 'estrela':
        tipo_selecionado[0] = 'planeta'
        btn_tipo.label.set_text('Tipo: Planeta')
        massa_selecionada[0] = 6e24
        txt_massa.set_val(str(massa_selecionada[0]))
    elif tipo_selecionado[0] == 'planeta':
        tipo_selecionado[0] = 'buraco negro'
        btn_tipo.label.set_text('Tipo: Buraco Negro')
        massa_selecionada[0] = 5e30
        txt_massa.set_val(str(massa_selecionada[0]))
    else:
        tipo_selecionado[0] = 'estrela'
        btn_tipo.label.set_text('Tipo: Estrela')
        massa_selecionada[0] = 2e30
        txt_massa.set_val(str(massa_selecionada[0]))

def set_massa(text):
    try:
        massa_selecionada[0] = float(text)
    except ValueError:
        pass

btn_plus.on_clicked(mostrar_controles)
btn_tipo.on_clicked(alternar_tipo)
txt_massa.on_submit(set_massa)

def set_estrela(event):
    tipo_selecionado[0] = 'estrela'
    massa_selecionada[0] = 2e30
    txt_massa.set_val(str(massa_selecionada[0]))

def set_planeta(event):
    tipo_selecionado[0] = 'planeta'
    massa_selecionada[0] = 6e24
    txt_massa.set_val(str(massa_selecionada[0]))

def set_bn(event):
    tipo_selecionado[0] = 'buraco negro'
    massa_selecionada[0] = 5e30
    txt_massa.set_val(str(massa_selecionada[0]))

def set_massa(text):
    try:
        massa_selecionada[0] = float(text)
    except ValueError:
        pass

txt_massa.on_submit(set_massa)


def adicionar_corpo(event):
    if event.inaxes != ax or not adicionando[0]:
        return
    tipo = tipo_selecionado[0]
    massa = massa_selecionada[0]
    cor = {'estrela': 'yellow', 'planeta': 'blue', 'buraco negro': 'black'}.get(tipo, 'white')
    novo = CorpoCeleste(tipo, massa, [event.xdata, event.ydata], [0, 0], cor)
    corpos.append(novo)
    desenhar_corpos(ax, corpos)
    fig.canvas.draw()
    ax_tipo.set_visible(False)
    ax_massa.set_visible(False)
    ax_instrucao.clear()
    ax_instrucao.set_axis_off()
    ax_instrucao.text(0.5, 0.5, 'Clique no + para adicionar um corpo celeste.',
                     ha='center', va='center', fontsize=12, color='black', fontweight='bold')
    fig.canvas.draw_idle()
    adicionando[0] = False


# Controle de animação

rodando = [False]
anim = [None]


def simular(event=None):
    # Manual step (usado para clique)
    atualizar_posicoes(corpos, 1e5)
    desenhar_corpos(ax, corpos)
    fig.canvas.draw()


def animar_frame(frame):
    if rodando[0]:
        atualizar_posicoes(corpos, 1e5)
        desenhar_corpos(ax, corpos)
        # Não precisa de fig.canvas.draw() aqui, FuncAnimation faz isso

def play(event):
    rodando[0] = True
    if anim[0] is None:
        anim[0] = FuncAnimation(fig, animar_frame, interval=30)

def pause(event):
    rodando[0] = False

btn_play.on_clicked(play)
btn_pause.on_clicked(pause)

fig.canvas.mpl_connect('button_press_event', simular)
fig.canvas.mpl_connect('button_press_event', adicionar_corpo)
desenhar_corpos(ax, corpos)
fig.canvas.mpl_connect('button_press_event', on_press)
fig.canvas.mpl_connect('button_release_event', on_release)
fig.canvas.mpl_connect('motion_notify_event', on_motion)
fig.canvas.mpl_connect('scroll_event', on_scroll)
plt.show()
