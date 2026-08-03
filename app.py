from flask import Flask, render_template_string

app = Flask(__name__)

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Defesa Civil - Alerta Latvéria</title>
    
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

    <style>
        * { box-sizing: border-box; font-family: 'Inter', sans-serif; margin: 0; padding: 0; }
        body { background-color: #0f172a; color: #f8fafc; padding-bottom: 30px; }
        
        /* HEADER */
        header { 
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); 
            padding: 20px; 
            text-align: center; 
            border-bottom: 2px solid #334155;
            box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        }
        header h1 { font-size: 22px; font-weight: 800; color: #ef4444; letter-spacing: 0.5px; }
        header p { font-size: 13px; color: #94a3b8; margin-top: 4px; }

        .container { max-width: 850px; margin: 15px auto; padding: 0 12px; }

        /* PAINEL DE ALERTA PRINCIPAL */
        .alert-card {
            background: #1e293b;
            border-radius: 12px;
            padding: 18px;
            margin-bottom: 15px;
            border: 1px solid #334155;
            box-shadow: 0 8px 20px rgba(0,0,0,0.25);
            text-align: center;
        }

        .status-badge {
            display: inline-block;
            padding: 10px 20px;
            border-radius: 30px;
            font-size: 16px;
            font-weight: 700;
            color: white;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            transition: all 0.4s ease;
        }
        .verde { background: linear-gradient(135deg, #10b981 0%, #059669 100%); }
        .amarelo { background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%); }
        .vermelho { background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%); }

        .orientacao-text { margin-top: 12px; font-size: 14px; color: #cbd5e1; font-weight: 500; }

        /* BARRA DE PROGRESSO DO REFRESH */
        .timer-container { margin-top: 15px; background: #0f172a; border-radius: 10px; height: 6px; overflow: hidden; }
        .timer-bar { height: 100%; width: 100%; background: #3b82f6; transition: width 1s linear; }

        /* CARDS DE ESTATÍSTICA */
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 10px; margin-bottom: 15px; }
        .stat-card {
            background: #1e293b;
            border-radius: 10px;
            padding: 12px;
            text-align: center;
            border: 1px solid #334155;
        }
        .stat-card span { display: block; font-size: 11px; color: #94a3b8; font-weight: 600; text-transform: uppercase; }
        .stat-card strong { font-size: 16px; color: #f8fafc; font-weight: 700; margin-top: 4px; display: block; }

        /* SEÇÕES */
        .section-title { font-size: 16px; font-weight: 700; color: #f8fafc; margin-bottom: 10px; display: flex; align-items: center; gap: 8px; }

        /* MAPA */
        #map { height: 360px; width: 100%; border-radius: 12px; border: 1px solid #334155; margin-bottom: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.3); }

        /* BOTÕES INTERATIVOS */
        .actions-bar { display: flex; gap: 8px; margin-bottom: 15px; flex-wrap: wrap; }
        .btn-action {
            flex: 1;
            min-width: 140px;
            padding: 10px;
            background: #334155;
            color: #f8fafc;
            border: none;
            border-radius: 8px;
            font-weight: 600;
            font-size: 12px;
            cursor: pointer;
            transition: all 0.2s;
            text-align: center;
        }
        .btn-action:hover { background: #475569; transform: translateY(-1px); }
        .btn-danger { background: #7f1d1d; color: #fca5a5; }
        .btn-danger:hover { background: #991b1b; }

        /* HISTÓRICO DE LOGS */
        .log-container {
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 10px;
            padding: 10px;
            max-height: 140px;
            overflow-y: auto;
            margin-bottom: 15px;
        }
        .log-item {
            padding: 8px 10px;
            border-radius: 6px;
            font-size: 12px;
            margin-bottom: 6px;
            background: #1e293b;
            border-left: 4px solid #3b82f6;
            animation: fadeIn 0.3s ease;
        }
        .log-item.verde { border-left-color: #10b981; }
        .log-item.amarelo { border-left-color: #f59e0b; }
        .log-item.vermelho { border-left-color: #ef4444; }

        /* LINHA DO TEMPO PROTOCOLO */
        .timeline { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; }
        .timeline-card {
            background: #1e293b;
            border-radius: 10px;
            padding: 14px;
            border: 1px solid #334155;
            border-left: 4px solid #3b82f6;
        }
        .timeline-card h3 { font-size: 14px; color: #60a5fa; margin-bottom: 6px; font-weight: 700; }
        .timeline-card p { font-size: 12px; color: #94a3b8; line-height: 1.4; }

        /* RÓTULOS LEAFLET */
        .rotulo-latveria {
            background: rgba(15, 23, 42, 0.9);
            color: #f8fafc;
            border: 1px solid #475569;
            border-radius: 6px;
            font-weight: 700;
            font-size: 11px;
            padding: 4px 8px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.5);
        }
        .rotulo-risco {
            background: rgba(239, 68, 68, 0.95);
            color: white;
            border: 1px solid #ffffff;
            border-radius: 6px;
            font-weight: 700;
            font-size: 11px;
            padding: 4px 8px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.5);
        }

        footer { text-align: center; font-size: 12px; color: #64748b; margin-top: 25px; }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(-5px); }
            to { opacity: 1; transform: translateY(0); }
        }
    </style>
</head>
<body>

    <header>
        <h1>🚨 DEFESA CIVIL DE LATVÉRIA</h1>
        <p>Sistema Tático de Monitoramento & Gestão de Emergências</p>
    </header>

    <div class="container">

        <section class="alert-card">
            <div id="status-badge" class="status-badge verde">
                🟢 STATUS: CONDIÇÕES NORMAIS
            </div>
            <p id="orientacao" class="orientacao-text">Monitoramento contínuo das encostas e índice pluviométrico...</p>
            
            <div class="timer-container" title="Tempo restante para a próxima checagem do radar">
                <div id="timer-bar" class="timer-bar"></div>
            </div>
        </section>

        <div class="stats-grid">
            <div class="stat-card">
                <span>🌧️ Índice de Chuva</span>
                <strong id="stat-chuva">12 mm/h</strong>
            </div>
            <div class="stat-card">
                <span>⛰️ Risco de Encosta</span>
                <strong id="stat-risco" style="color: #10b981;">BAIXO</strong>
            </div>
            <div class="stat-card">
                <span>🏫 Abrigos Ativos</span>
                <strong id="stat-abrigos">1 Disponível</strong>
            </div>
        </div>

        <h2 class="section-title">🗺️ Mapa Tático em Tempo Real (Satélite)</h2>
        <div id="map"></div>

        <div class="actions-bar">
            <button class="btn-action" onclick="focarAbrigo()">🏫 Focalizar Abrigo N° 1</button>
            <button class="btn-action" onclick="focarMorro()">⛰️ Ver Área de Risco</button>
            <button class="btn-action btn-danger" onclick="testarSirene()">📢 Testar Sirene</button>
        </div>

        <h2 class="section-title">📜 Registro de Ocorrências (Atualização: 60s)</h2>
        <div id="log-container" class="log-container">
            <div class="log-item verde">
                <strong>[SISTEMA]:</strong> Conexão estabelecida com a rede de sensores de Latvéria.
            </div>
        </div>

        <h2 class="section-title">📋 Protocolo Oficial de Emergência</h2>
        <div class="timeline">
            <div class="timeline-card">
                <h3>⏳ Primeiras 2 Horas</h3>
                <p>Acionamento das sirenes de emergência, isolamento periférico e deslocamento imediato de equipes SAMU e Bombeiros.</p>
            </div>
            <div class="timeline-card">
                <h3>⏳ Primeiras 24 Horas</h3>
                <p>Busca e salvamento nas áreas afetadas, triagem médica pré-hospitalar e abertura do Abrigo Oficial N° 1.</p>
            </div>
            <div class="timeline-card">
                <h3>⏳ Primeira Semana</h3>
                <p>Distribuição de mantimentos e remédios, suporte psicológico e perícia do solo pela equipe técnica.</p>
            </div>
        </div>

    </div>

    <footer>
        Comissão Nacional de Investigação e Reconstrução de Latvéria (CNIRL) © 2026
    </footer>

    <script>
        const lat = -15.8200;
        const lon = -48.1100;

        const map = L.map('map').setView([lat, lon], 14);

        // MAPA SATÉLITE ESRI
        L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
            maxZoom: 19,
            attribution: '© Esri Satellite'
        }).addTo(map);

        // MARCADORES
        const centroMarker = L.marker([lat, lon]).addTo(map)
            .bindPopup("<b>🏘️ Cidade de Latvéria</b><br>Centro Urbano Principal.")
            .bindTooltip("🏘️ Cidade de Latvéria", { permanent: true, direction: 'top', className: 'rotulo-latveria' });

        L.marker([lat + 0.007, lon - 0.012]).addTo(map)
            .bindPopup("<b>📍 Setor Sol Nascente</b><br>Área sob monitoramento constante.")
            .bindTooltip("📍 Setor Sol Nascente", { permanent: true, direction: 'left', className: 'rotulo-latveria' });

        const abrigoMarker = L.marker([lat - 0.009, lon - 0.005]).addTo(map)
            .bindPopup("<b>🏫 Abrigo Oficial N° 1 - Latvéria</b><br>Ponto seguro de apoio e alojamento.")
            .bindTooltip("🏫 Abrigo N° 1 (Latvéria)", { permanent: true, direction: 'bottom', className: 'rotulo-latveria' });

        const zonaRisco = L.circle([lat + 0.006, lon + 0.008], {
            color: '#10b981',
            fillColor: '#10b981',
            fillOpacity: 0.5,
            radius: 650
        }).addTo(map).bindPopup("<b>⚠️ Morro da Latvéria</b><br>Monitoramento de deslizamentos.");

        L.circleMarker([lat + 0.006, lon + 0.008], { radius: 1, opacity: 0 }).addTo(map)
            .bindTooltip("⚠️ Morro da Latvéria (Encosta)", { permanent: true, direction: 'center', className: 'rotulo-risco' });

        L.polyline([
            [lat + 0.006, lon + 0.008],
            [lat, lon],
            [lat - 0.009, lon - 0.005]
        ], { color: '#a855f7', weight: 4, dashArray: '6, 6' }).addTo(map).bindPopup("<b>Rota de Evacuação Oficial</b>");

        // FUNÇÕES DOS BOTÕES
        function focarAbrigo() {
            map.flyTo([lat - 0.009, lon - 0.005], 16, { duration: 1.5 });
            abrigoMarker.openPopup();
        }

        function focarMorro() {
            map.flyTo([lat + 0.006, lon + 0.008], 15, { duration: 1.5 });
            zonaRisco.openPopup();
        }

        function testarSirene() {
            alert("📢 SIRENE TESTE: Atenção moradores de Latvéria! Este é apenas um teste do sistema de alerta.");
        }

        // DADOS E LOGICA DE ALERTAS
        const statusBadge = document.getElementById('status-badge');
        const orientacao = document.getElementById('orientacao');
        const logContainer = document.getElementById('log-container');
        const timerBar = document.getElementById('timer-bar');

        const statChuva = document.getElementById('stat-chuva');
        const statRisco = document.getElementById('stat-risco');

        const alertas = [
            { 
                classe: 'verde', 
                texto: '🟢 STATUS: CONDIÇÕES NORMAIS', 
                msg: 'Solo estável no Morro da Latvéria. Nenhuma anomalia detectada.',
                chuva: '10 mm/h',
                riscoText: 'BAIXO',
                riscoCor: '#10b981',
                cor: '#10b981'
            },
            { 
                classe: 'amarelo', 
                texto: '⚠️ ATENÇÃO: CHUVAS INTENSAS', 
                msg: 'Chuva acumulada na encosta. Moradores do Setor Sol Nascente fiquem alerta!',
                chuva: '45 mm/h',
                riscoText: 'MODERADO',
                riscoCor: '#f59e0b',
                cor: '#f59e0b'
            },
            { 
                classe: 'vermelho', 
                texto: '🚨 ALERTA MÁXIMO: RISCO DE DESLIZAMENTO!', 
                msg: 'EVACUAÇÃO IMEDIATA! Dirija-se ao Abrigo N° 1 pela rota indicada no mapa.',
                chuva: '90 mm/h',
                riscoText: 'ALTO / CRÍTICO',
                riscoCor: '#ef4444',
                cor: '#ef4444'
            }
        ];

        let tempoRestante = 60;

        function atualizarContadorBarra() {
            tempoRestante--;
            const percentual = (tempoRestante / 60) * 100;
            timerBar.style.width = percentual + '%';

            if (tempoRestante <= 0) {
                tempoRestante = 60;
                dispararAlertaAleatorio();
            }
        }

        function dispararAlertaAleatorio() {
            const alertaSorteado = alertas[Math.floor(Math.random() * alertas.length)];

            statusBadge.className = 'status-badge ' + alertaSorteado.classe;
            statusBadge.innerHTML = alertaSorteado.texto;
            orientacao.innerText = alertaSorteado.msg;

            statChuva.innerText = alertaSorteado.chuva;
            statRisco.innerText = alertaSorteado.riscoText;
            statRisco.style.color = alertaSorteado.riscoCor;

            zonaRisco.setStyle({
                color: alertaSorteado.cor,
                fillColor: alertaSorteado.cor
            });

            const horaAtual = new Date().toLocaleTimeString();
            
            // ADICIONA O LOG NO TOPO DA LISTA
            const novoLog = document.createElement('div');
            novoLog.className = 'log-item ' + alertaSorteado.classe;
            novoLog.innerHTML = `<strong>[${horaAtual}]:</strong> ${alertaSorteado.msg}`;
            logContainer.insertBefore(novoLog, logContainer.firstChild);

            if (alertaSorteado.classe === 'vermelho') {
                alert("🚨 ALERTA MÁXIMO DA DEFESA CIVIL: Risco iminente no Morro da Latvéria!");
            }
        }

        // CRONÔMETRO DE REGRESSÃO
        setInterval(atualizarContadorBarra, 1000);
    </script>

</body>
</html>"""

@app.route("/")
def home():
    return render_template_string(HTML_TEMPLATE)

if __name__ == "__main__":
    app.run(debug=True)
