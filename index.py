import gzip

# HTML CON XCLK EN 5MHz PARA EVITAR SOBRECALENTAMIENTO
html_content = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>ESP32-CAM Stream Lunar</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #0a0a2a;
            color: #EFEFEF;
            margin: 0;
            padding: 10px;
            font-size: 14px;
        }
        .main-container {
            display: flex;
            flex-wrap: wrap;
            gap: 15px;
            max-width: 1200px;
            margin: 0 auto;
        }
        .control-panel {
            min-width: 250px;
            background: #1e1e3a;
            padding: 15px;
            border-radius: 8px;
            border: 1px solid #4fc3f7;
        }
        .stream-container {
            flex: 1;
            min-width: 300px;
            text-align: center;
        }
        #stream {
            max-width: 100%;
            max-height: 80vh;
            border: 2px solid #4fc3f7;
            border-radius: 8px;
            background: #000;
        }
        .control-group {
            margin: 15px 0;
        }
        label {
            display: block;
            color: #b3e5fc;
            margin-bottom: 5px;
            font-size: 14px;
        }
        select, input[type="range"] {
            width: 100%;
            background: #2d2d4a;
            color: #fff;
            border: 1px solid #4fc3f7;
            border-radius: 4px;
            padding: 8px;
            box-sizing: border-box;
        }
        button {
            background: #0288d1;
            color: white;
            border: none;
            padding: 12px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
            margin: 8px 0;
            width: 100%;
            font-weight: bold;
        }
        button:hover {
            background: #03a9f4;
        }
        button#toggle-stream {
            background: #4caf50;
        }
        button#toggle-stream.stop {
            background: #f44336;
        }
        .xclk-fixed {
            background: rgba(79, 195, 247, 0.2);
            padding: 12px;
            border-radius: 6px;
            margin: 15px 0;
            border: 2px solid #4fc3f7;
            text-align: center;
        }
        .xclk-fixed span {
            color: #4fc3f7;
            font-weight: bold;
            font-size: 16px;
        }
        .range-labels {
            display: flex;
            justify-content: space-between;
            font-size: 12px;
            color: #b3e5fc;
            margin-top: 5px;
        }
        .status-info {
            background: rgba(255,255,255,0.1);
            padding: 10px;
            border-radius: 6px;
            margin: 10px 0;
            text-align: center;
            border-left: 4px solid #4fc3f7;
        }
        h3 {
            color: #4fc3f7;
            text-align: center;
            margin-top: 0;
        }
        @media (max-width: 768px) {
            .main-container {
                flex-direction: column;
            }
            .control-panel {
                min-width: auto;
            }
        }
    </style>
</head>
<body>
    <div class="main-container">
        <!-- Panel de Control -->
        <div class="control-panel">
            <h3>🌙 ESP32-CAM Lunar</h3>
            
            <!-- Configuración XCLK Fija 8MHz -->
            <div class="xclk-fixed">
                <span>XCLK Configurado: 8MHz</span>
            </div>

            <!-- Controles Principales -->
            <div class="control-group">
                <label for="framesize">Resolución:</label>
                <select id="framesize">
                    <option value="10">VGA (640x480)</option>
                    <option value="11">SVGA (800x600)</option>
                    <option value="13" selected>HD (1280x720)</option>
                </select>
            </div>

            <!-- Botones de Acción -->
            <button id="toggle-stream">Iniciar Stream</button>
            <button id="get-still">Capturar Foto</button>

            <!-- Estado -->
            <div class="status-info">
                <strong>Estado:</strong> <span id="stream-status">Inactivo</span>
            </div>
        </div>

        <!-- Área del Stream -->
        <div class="stream-container">
            <img id="stream" src="" crossorigin="anonymous" alt="Stream Lunar">
        </div>
    </div>

    <script>
        document.addEventListener('DOMContentLoaded', function() {
            var baseHost = window.location.origin;
            var streamUrl = baseHost + ':81';
            var isStreaming = false;
            var stream = document.getElementById('stream');
            var toggleBtn = document.getElementById('toggle-stream');
            var statusEl = document.getElementById('stream-status');

            // Configurar XCLK a 8MHz automáticamente al cargar
            function setXCLKto8MHz() {
                fetch(baseHost + '/xclk?xclk=8')
                    .then(response => {
                        if (response.ok) {
                            console.log('XCLK configurado a 8MHz');
                        }
                    })
                    .catch(error => {
                        console.error('Error configurando XCLK:', error);
                    });
            }

            // Ejecutar al cargar la página
            setXCLKto8MHz();

            // Control del Stream
            function toggleStream() {
                if (isStreaming) {
                    stream.src = '';
                    toggleBtn.textContent = 'Iniciar Stream';
                    toggleBtn.classList.remove('stop');
                    statusEl.textContent = 'Inactivo';
                    isStreaming = false;
                } else {
                    stream.src = streamUrl + '/stream';
                    toggleBtn.textContent = 'Detener Stream';
                    toggleBtn.classList.add('stop');
                    statusEl.textContent = 'Transmitiendo';
                    isStreaming = true;
                }
            }

            toggleBtn.onclick = toggleStream;

            // Capturar foto
            document.getElementById('get-still').onclick = function() {
                if (isStreaming) toggleStream();
                stream.src = baseHost + '/capture?_cb=' + Date.now();
            };

            // Actualizar configuración en ESP32
            function updateConfig(element) {
                var value = element.value;
                fetch(baseHost + '/control?var=' + element.id + '&val=' + value)
                    .catch(error => console.error('Error:', error));
            }

            // Configurar eventos para controles
            var controls = ['framesize', 'quality', 'brightness', 'contrast', 'aec_value'];
            controls.forEach(function(controlId) {
                document.getElementById(controlId).onchange = function() {
                    updateConfig(this);
                };
            });

            // Manejar errores del stream
            stream.onerror = function() {
                if (isStreaming) {
                    console.log('Reconectando stream...');
                    setTimeout(function() {
                        stream.src = streamUrl + '/stream';
                    }, 2000);
                }
            };
        });
    </script>
</body>
</html>'''

print("Tamaño original:", len(html_content), "bytes")

# Comprimir a GZIP
compressed = gzip.compress(html_content.encode('utf-8'))
print("Tamaño comprimido:", len(compressed), "bytes")

# Convertir a formato Arduino
print("\n// Copia esto en tu Arduino:")
print("const uint8_t LUNAR_STREAM_HTML[] PROGMEM = {")

hex_lines = []
for i in range(0, len(compressed), 12):
    line_bytes = compressed[i:i+12]
    hex_line = ", ".join([f"0x{b:02X}" for b in line_bytes])
    hex_lines.append(hex_line)

for i, line in enumerate(hex_lines):
    if i == len(hex_lines) - 1:
        print(f"  {line}")
    else:
        print(f"  {line},")

print("};")
print(f"const size_t LUNAR_STREAM_HTML_LEN = {len(compressed)};")