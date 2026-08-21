const languages = [
["en","English 🇬🇧"],["hi","Hindi 🇮🇳"],["bn","Bengali 🇮🇳"],
["ta","Tamil 🇮🇳"],["te","Telugu 🇮🇳"],["kn","Kannada 🇮🇳"],
["ml","Malayalam 🇮🇳"],["mr","Marathi 🇮🇳"],["gu","Gujarati 🇮🇳"],
["pa","Punjabi 🇮🇳"],["or","Odia 🇮🇳"],["as","Assamese 🇮🇳"],
["ur","Urdu 🇵🇰"]
];

const voice = document.getElementById("voiceLang");
const src = document.getElementById("srcLang");
const tgt = document.getElementById("tgtLang");

languages.forEach(([c,n])=>{
    voice.innerHTML += `<option value="${c}">${n}</option>`;
    src.innerHTML += `<option value="${c}">${n}</option>`;
    tgt.innerHTML += `<option value="${c}">${n}</option>`;
});

let isRecording = false;

async function startVoice(){
    if(isRecording) return;
    isRecording=true;

    document.getElementById("mic").classList.add("active");
    document.getElementById("startBtn").disabled=true;
    document.getElementById("stopBtn").disabled=false;
    document.getElementById("doneCheck").checked=false;

    document.getElementById("inputText").value="🎤 Listening...";
    document.getElementById("outputText").value="⏳ Processing...";

    try{
        const res=await fetch("/voice",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({target:voice.value})});
        const raw=await res.text();
        let data;

        try{ data=JSON.parse(raw); }
        catch{ alert("Server error"); console.log(raw); stopVoice(); return; }

        if(data.error){ alert(data.error); stopVoice(); return; }

        inputText.value="[Detected: "+data.detected_lang+"]\n"+data.input;
        outputText.value=data.translated;

        if(data.audio)new Audio("/audio/"+data.audio).play();

        doneCheck.checked=true;

    }catch(err){ alert(err); }

    stopVoice();
}

function stopVoice(){
    isRecording=false;
    mic.classList.remove("active");
    startBtn.disabled=false;
    stopBtn.disabled=true;
}

async function translateText(){
    if(!inputBox.value.trim()){ alert("Enter text"); return; }

    outputBox.value="⏳ Translating...";

    const res=await fetch("/text",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text:inputBox.value,src:src.value,tgt:tgt.value})});
    const raw=await res.text();
    let data;

    try{ data=JSON.parse(raw); }
    catch{ alert("Server error"); console.log(raw); return; }

    if(data.error){ alert(data.error); return; }

    outputBox.value=data.translated;

    if(data.audio)new Audio("/audio/"+data.audio).play();
}

function copyText(){navigator.clipboard.writeText(outputBox.value);}
function pasteText(){navigator.clipboard.readText().then(t=>inputBox.value+=t);}