import gzip

# HTML CON XCLK EN 5MHz PARA EVITAR SOBRECALENTAMIENTO
html_content = '''<!DOCTYPE html>
<html>

<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>ESP32-CAM Lunar</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #0a0a2a;
            color: #EFEFEF;
            margin: 0;
            padding: 10px;
        }

        .container {
            display: flex;
            flex-wrap: wrap;
            gap: 15px;
            max-width: 1200px;
            margin: 0 auto;
        }

        .controls {
            min-width: 250px;
            background: #1e1e3a;
            padding: 15px;
            border-radius: 8px;
            border: 1px solid #4fc3f7;
        }

        .stream-box {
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

        .control {
            margin: 15px 0;
        }

        label {
            display: block;
            color: #b3e5fc;
            margin-bottom: 5px;
        }

        select {
            width: 100%;
            background: #2d2d4a;
            color: #fff;
            border: 1px solid #4fc3f7;
            border-radius: 4px;
            padding: 8px;
        }

        button {
            background: #0288d1;
            color: white;
            border: none;
            padding: 12px;
            border-radius: 5px;
            cursor: pointer;
            margin: 8px 0;
            width: 100%;
            font-weight: bold;
        }

        button#toggle-stream {
            background: #4caf50;
        }

        button#toggle-stream.stop {
            background: #f44336;
        }

        .xclk-info {
            background: rgba(79, 195, 247, 0.2);
            padding: 10px;
            border-radius: 6px;
            margin: 15px 0;
            border: 2px solid #4fc3f7;
            text-align: center;
        }

        /* MEJORAS PARA EL TEXTO */
        .text_info {
            font-size: 14px;
            line-height: 1.6;
            text-align: justify;
            background: rgba(255, 255, 255, 0.05);
            padding: 15px;
            border-radius: 8px;
            border-left: 3px solid #4fc3f7;
            margin: 15px 0;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
        }

        .text_info p {
            margin: 0 0 12px 0;
        }

        .text_info p:last-child {
            margin-bottom: 0;
        }

        .moon-icon {
            font-size: 18px;
            margin-right: 5px;
            vertical-align: middle;
        }

        .highlight {
            color: #4fc3f7;
            font-weight: 600;
        }

        .quote {
            font-style: italic;
            color: #b3e5fc;
            border-left: 2px solid #0288d1;
            padding-left: 10px;
            margin: 10px 0;
        }

        .status {
            background: rgba(255, 255, 255, 0.1);
            padding: 10px;
            border-radius: 6px;
            margin: 10px 0;
            text-align: center;
        }

        h3 {
            color: #4fc3f7;
            text-align: center;
            margin-top: 0;
            font-size: 1.4em;
        }
    </style>
</head>

<body>
    <div class="container">
        <div class="controls">
            <h3>🌙 ESP32-CAM Lunar</h3>

            <div class="xclk-info">
                XCLK: 8MHz
            </div>
            <div class="xclk-info">
                🌓 Gibosa Creciente
            </div>
            <div class="xclk-info">
                Distancia: 374,320.53 km
            </div>
            <div class="control">
                <label for="framesize">Resolución:</label>
                <select id="framesize">
                    <option value="10">VGA (640x480)</option>
                    <option value="11">SVGA (800x600)</option>
                    <option value="13" selected>HD (1280x720)</option>
                </select>
            </div>

            <!-- TEXTO MEJORADO -->
            <div class="text_info">
                <p><span class="moon-icon">🌓</span> La Luna sale por el este a media tarde y se posiciona alta en la zona oriental del cielo al atardecer. La Luna es entonces visible en la mayor parte del cielo nocturno hasta unas horas antes del amanecer.</p>
                
                <div class="quote">
                    "La palabra <span class="highlight">'gibosa'</span> apareció por primera vez en el siglo XIV y tiene sus raíces en la palabra latina <span class="highlight">'gibbosus'</span> que significa 'jorobada'."
                </div>
                
                <p>Esta fase lunar ocurre cuando la Luna está iluminada entre el 50% y el 99%, mostrando su característica forma convexa que anticipa la llegada de la Luna Llena.</p>
            </div>

            <button id="toggle-stream">Iniciar Stream</button>
            <button id="get-still">Capturar Foto</button>

            <div class="status">
                <strong>Estado:</strong> <span id="stream-status">Inactivo</span>
            </div>
        </div>

        <div class="stream-box">
            <img id="stream" src="" alt="Stream Lunar">
        </div>
    </div>

    <script>
        var baseHost = window.location.origin;
        var streamUrl = baseHost + ':81';
        var isStreaming = false;
        var stream = document.getElementById('stream');
        var toggleBtn = document.getElementById('toggle-stream');
        var statusEl = document.getElementById('stream-status');

        // Configurar XCLK a 8MHz
        fetch(baseHost + '/xclk?xclk=8');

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

        // Capturar foto
        function captureStill() {
            if (isStreaming) {
                stream.src = '';
                toggleBtn.textContent = 'Iniciar Stream';
                toggleBtn.classList.remove('stop');
                statusEl.textContent = 'Inactivo';
                isStreaming = false;
            }
            stream.src = baseHost + '/capture?_cb=' + Date.now();
            statusEl.textContent = 'Foto capturada';
        }

        // Cambiar resolución
        function changeResolution() {
            var value = document.getElementById('framesize').value;
            fetch(baseHost + '/control?var=framesize&val=' + value);
        }

        // Eventos
        toggleBtn.onclick = toggleStream;
        document.getElementById('get-still').onclick = captureStill;
        document.getElementById('framesize').onchange = changeResolution;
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