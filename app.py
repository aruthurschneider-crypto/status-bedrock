from flask import Flask, request, render_template_string
from mcstatus import BedrockServer

app = Flask(__name__)

HTML = '''
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Status Minecraft Bedrock</title>
    <style>
        body { font-family: Arial, sans-serif; background: #121212; color: #fff; text-align: center; padding: 40px 20px; }
        .card { background: #1e1e1e; max-width: 400px; margin: 0 auto; padding: 25px; border-radius: 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.5); }
        input { width: 80%; padding: 10px; margin: 8px 0; border-radius: 6px; border: 1px solid #333; background: #2a2a2a; color: #fff; }
        button { width: 85%; padding: 12px; background: #28a745; color: white; border: none; border-radius: 6px; font-weight: bold; cursor: pointer; margin-top: 10px; }
        .result { margin-top: 20px; padding: 15px; border-radius: 8px; text-align: left; }
        .online { background: #1b3e20; border: 1px solid #28a745; }
        .offline { background: #3e1b1b; border: 1px solid #dc3545; }
    </style>
</head>
<body>
    <div class="card">
        <h2>Status Bedrock</h2>
        <form method="POST">
            <input type="text" name="ip" placeholder="IP do Servidor (ex: play.exemplo.com)" value="{{ ip }}" required><br>
            <input type="number" name="port" placeholder="Porta (Padrão: 19132)" value="{{ port }}"><br>
            <button type="submit">Consultar Servidor</button>
        </form>

        {% if status %}
            {% if status.online %}
                <div class="result online">
                    <h3 style="color: #28a745; margin-top:0;">● ONLINE</h3>
                    <p><strong>MOTD:</strong> {{ status.motd }}</p>
                    <p><strong>Jogadores:</strong> {{ status.players_online }} / {{ status.players_max }}</p>
                    <p><strong>Versão:</strong> {{ status.version }}</p>
                    <p><strong>Latência:</strong> {{ status.latency }} ms</p>
                </div>
            {% else %}
                <div class="result offline">
                    <h3 style="color: #dc3545; margin-top:0;">● OFFLINE</h3>
                    <p>Não foi possível conectar ao IP/Porta informados.</p>
                </div>
            {% endif %}
        {% endif %}
    </div>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def home():
    status = None
    ip = ''
    port = '19132'

    if request.method == 'POST':
        ip = request.form.get('ip', '').strip()
        port = request.form.get('port', '19132').strip() or '19132'
        
        try:
            server = BedrockServer.lookup(f"{ip}:{int(port)}")
            res = server.status()
            
            status = {
                'online': True,
                'motd': getattr(res.motd, 'clean', str(res.motd)),
                'players_online': res.players.online,
                'players_max': res.players.max,
                'version': res.version.name,
                'latency': round(res.latency, 1)
            }
        except Exception:
            status = {'online': False}

    return render_template_string(HTML, status=status, ip=ip, port=port)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
