<!DOCTYPE html>
<html lang="tl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Tagalog Edge TTS</title>
<style>
  body { font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; padding: 20px; max-width: 600px; margin: auto; }
  h2 { text-align: center; color: #38bdf8; }
  textarea, select, input, button { width: 100%; box-sizing: border-box; margin-top: 8px; margin-bottom: 16px; padding: 12px; border-radius: 8px; border: 1px solid #334155; background: #1e293b; color: white; font-size: 16px; }
  button { background: #0284c7; border: none; font-weight: bold; cursor: pointer; }
  button:disabled { background: #475569; }
  label { font-size: 14px; color: #94a3b8; }
  audio { width: 100%; margin-top: 10px; }
  .dl-btn { display: none; text-align: center; background: #16a34a; color: white; padding: 12px; border-radius: 8px; text-decoration: none; font-weight: bold; margin-top: 10px; }
</style>
</head>
<body>
  <h2>Tagalog Edge TTS</h2>
  <label>I-paste ang Script:</label>
  <textarea id="text" rows="6" placeholder="I-paste ang imong Tagalog script diri..."></textarea>
  
  <label>O Mag-upload og .TXT / .SRT File:</label>
  <input type="file" id="fileInput" accept=".txt,.srt">

  <label>Pilia ang Tingog:</label>
  <select id="voice">
    <option value="fil-PH-AngeloNeural">Angelo (Lalaki)</option>
    <option value="fil-PH-BlessicaNeural">Blessica (Babaye)</option>
  </select>

  <label>Kapaspason (Speed): <span id="rateVal">0%</span></label>
  <input type="range" id="rate" min="-50" max="50" value="0" step="5" oninput="document.getElementById('rateVal').innerText = (this.value >= 0 ? '+' : '') + this.value + '%'">

  <button id="genBtn" onclick="generateTTS()">Generate MP3</button>
  <div id="status" style="text-align:center; color:#fbbf24; font-size:14px;"></div>
  <audio id="player" controls style="display:none;"></audio>
  <a id="dlLink" class="dl-btn" download="tagalog_voiceover.mp3">Download MP3</a>

<script>
document.getElementById('fileInput').addEventListener('change', function(e) {
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = function(evt) {
    let content = evt.target.result;
    if (file.name.toLowerCase().endsWith('.srt')) {
      content = content.replace(/\d+\r?\n\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}/g, '');
      content = content.split(/\r?\n/).map(l => l.trim()).filter(Boolean).join(' ');
    }
    document.getElementById('text').value = content;
  };
  reader.readAsText(file);
});

async function generateTTS() {
  const text = document.getElementById('text').value.trim();
  if (!text) return alert("Pagbutang una og text!");
  const voice = document.getElementById('voice').value;
  const rateNum = parseInt(document.getElementById('rate').value);
  const rate = (rateNum >= 0 ? '+' : '') + rateNum + '%';
  
  const btn = document.getElementById('genBtn');
  const status = document.getElementById('status');
  btn.disabled = true;
  status.innerText = "Nag-generate og audio... Palihug huwat.";

  try {
    const reqId = crypto.randomUUID().replace(/-/g, '');
    const host = ["speech", "platform", "bing", "com"].join(".");
    const token = "6A5AA1D4EAFF4E9FB37E23D68491D6F4";
    const ws = new WebSocket(`wss://${host}/consumer/speech/synthesize/readaloud/edge/v1?TrustedClientToken=${token}&ConnectionId=${reqId}`);
    
    let audioChunks = [];
    ws.onopen = () => {
      const configMsg = `Content-Type:application/json; charset=utf-8\r\nPath:speech.config\r\n\r\n{"context":{"synthesis":{"audio":{"metadataoptions":{"sentenceBoundaryEnabled":"false","wordBoundaryEnabled":"false"},"outputFormat":"audio-24khz-48kbitrate-mono-mp3"}}}}`;
      ws.send(configMsg);

      const escapedText = text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
      const ns = ["http://www", "w3", "org/2001/10/synthesis"].join(".");
      const ssml = `<speak version='1.0' xmlns='${ns}' xml:lang='fil-PH'><voice name='${voice}'><prosody rate='${rate}'>${escapedText}</prosody></voice></speak>`;
      const ssmlMsg = `X-RequestId:${reqId}\r\nContent-Type:application/ssml+xml\r\nPath:ssml\r\n\r\n${ssml}`;
      ws.send(ssmlMsg);
    };

    ws.onmessage = async (event) => {
      if (typeof event.data === 'string') {
        if (event.data.includes('Path:turn.end')) ws.close();
      } else {
        const buf = await event.data.arrayBuffer();
        const view = new DataView(buf);
        const headerLen = view.getUint16(0);
        audioChunks.push(buf.slice(2 + headerLen));
      }
    };

    ws.onclose = () => {
      if (audioChunks.length > 0) {
        const blob = new Blob(audioChunks, { type: 'audio/mp3' });
        const url = URL.createObjectURL(blob);
        const player = document.getElementById('player');
        const dl = document.getElementById('dlLink');
        player.src = url;
        player.style.display = 'block';
        dl.href = url;
        dl.style.display = 'block';
        status.innerText = "Human na!";
      } else {
        status.innerText = "Gibabagan sa Microsoft ang direct browser connection. Suwayi ang Streamlit Cloud o Google Colab.";
      }
      btn.disabled = false;
    };
  } catch (err) {
    status.innerText = "Error: " + err.message;
    btn.disabled = false;
  }
}
</script>
</body>
</html>
