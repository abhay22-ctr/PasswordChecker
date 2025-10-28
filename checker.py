from flask import Flask, render_template_string, request, jsonify
import math, secrets, string

app = Flask(__name__)

HTML = r"""<!doctype html>
<html lang='en'>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width,initial-scale=1'>
<title>Advanced Password Strength Checker</title>
<style>
body{font-family:Arial,sans-serif;background:#ffffff;color:#000;margin:0;padding:40px;text-align:center}
.card{display:inline-block;width:500px;max-width:90%;background:#ffffff;padding:20px;border-radius:12px;box-shadow:0 6px 25px rgba(0,0,0,0.1)}
button{cursor:pointer;border:none;border-radius:8px;padding:10px 12px}
button.primary{background:#3b82f6;color:white}
button.secondary{background:transparent;border:1px solid #444;color:#444}
input{width:100%;padding:10px;border-radius:8px;border:1px solid #ccc;background:#ffffff;color:#000}
.meter{height:12px;background:#ddd;border-radius:8px;margin-top:10px}
.meter-fill{height:100%;width:0%;background:#ef4444;border-radius:8px;transition:width .2s ease,background .3s ease}
#suggestions{font-size:14px;color:#333;margin-top:10px}
</style>
</head>
<body>
<div class='card'>
<h2>Password Strength Checker 🔐</h2>
<p>Type or generate a password to check its strength in real time.</p>
<input type='password' id='pwd' placeholder='Enter password'>
<div style='margin-top:10px;display:flex;gap:10px;justify-content:center'>
<button id='gen' class='primary'>Generate</button>
<button id='reveal' class='secondary'>Show</button>
<button id='copy' class='secondary'>Copy</button>
</div>
<div class='meter'><div class='meter-fill' id='fill'></div></div>
<div style='margin-top:8px'><strong id='level'>Type a password...</strong> | <span id='entropy'>Entropy: — bits</span></div>
<div id='suggestions'>Start typing to get feedback.</div>
</div>
<script>
const pwd=document.getElementById('pwd');
const fill=document.getElementById('fill');
const level=document.getElementById('level');
const entropy=document.getElementById('entropy');
const suggestions=document.getElementById('suggestions');
const gen=document.getElementById('gen');
const copy=document.getElementById('copy');
const reveal=document.getElementById('reveal');

function calcEntropy(p){let s=0;if(/[a-z]/.test(p))s+=26;if(/[A-Z]/.test(p))s+=26;if(/[0-9]/.test(p))s+=10;if(/[!@#$%^&*(),.?":{}|<>_+=\-\[\]\\\/]/.test(p))s+=32;if(!s)return 0;return +(p.length*Math.log2(s)).toFixed(2)}
function analyze(p){let feedback=[],score=0;if(p.length>=12)score+=2;else if(p.length>=8)score+=1;else feedback.push('Use at least 8 characters.');if(/[a-z]/.test(p))score++;else feedback.push('Add lowercase letters.');if(/[A-Z]/.test(p))score++;else feedback.push('Add uppercase letters.');if(/[0-9]/.test(p))score++;else feedback.push('Add numbers.');if(/[!@#$%^&*(),.?":{}|<>_+=\-\[\]\\\/]/.test(p))score++;else feedback.push('Add special characters.');if(/(.)\1{2,}/.test(p))feedback.push('Avoid repeating characters.');if(/(123|abc|qwerty)/i.test(p))feedback.push('Avoid sequences like 123 or abc.');return{entropy:calcEntropy(p),feedback}}

function update(){const p=pwd.value;if(!p){fill.style.width='0%';level.textContent='Type a password...';entropy.textContent='Entropy: — bits';suggestions.textContent='Start typing to get feedback.';return}const{entropy:e,feedback}=analyze(p);entropy.textContent='Entropy: '+e+' bits';let col='#ef4444';let lvl='Very Weak';if(e>=80){col='#10b981';lvl='Very Strong 💪'}else if(e>=60){col='#22c55e';lvl='Strong 🙂'}else if(e>=40){col='#f59e0b';lvl='Moderate 😐'}else if(e>=20){col='#ef4444';lvl='Weak 😕'}fill.style.width=Math.min(100,Math.round(e))+'%';fill.style.background=col;level.textContent=lvl;suggestions.innerHTML=feedback.length?'Suggestions:<br>'+feedback.map(f=>'- '+f).join('<br>'):'✅ Looks strong!'}

pwd.addEventListener('input',update);
gen.addEventListener('click',()=>{const lowers='abcdefghijklmnopqrstuvwxyz';const uppers='ABCDEFGHIJKLMNOPQRSTUVWXYZ';const nums='0123456789';const syms='!@#$%^&*()-_=+[]{}<>?';const all=lowers+uppers+nums+syms;let res='';res+=lowers[Math.floor(Math.random()*26)];res+=uppers[Math.floor(Math.random()*26)];res+=nums[Math.floor(Math.random()*10)];res+=syms[Math.floor(Math.random()*syms.length)];for(let i=4;i<16;i++)res+=all[Math.floor(Math.random()*all.length)];res=res.split('').sort(()=>0.5-Math.random()).join('');pwd.type='text';pwd.value=res;update();});
copy.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(pwd.value);copy.textContent='Copied!';setTimeout(()=>copy.textContent='Copy',1200);}catch(e){copy.textContent='Error';setTimeout(()=>copy.textContent='Copy',1200);}});
reveal.addEventListener('click',()=>{if(pwd.type==='password'){pwd.type='text';reveal.textContent='Hide'}else{pwd.type='password';reveal.textContent='Show'}});
</script>
</body>
</html>"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/generate')
def api_generate():
    length=int(request.args.get('length',16))
    alphabet=string.ascii_letters+string.digits+'!@#$%^&*()-_=+[]{}<>?'
    pwd=''.join(secrets.choice(alphabet) for _ in range(length))
    entropy=round(len(pwd)*math.log2(len(set(alphabet))),2)
    return jsonify({'password':pwd,'entropy':entropy})

if __name__=='__main__':
    app.run(debug=True, use_reloader=False)
