# data_utils.py — Synthetic dataset templates for Zoho × NVIDIA demo
# Moved out of the notebook to keep the AI pipeline logic front and centre.

LANGUAGES = [
    {"code": "hi", "name": "Hindi",     "weight": 0.35},
    {"code": "ta", "name": "Tamil",     "weight": 0.12},
    {"code": "te", "name": "Telugu",    "weight": 0.10},
    {"code": "bn", "name": "Bengali",   "weight": 0.10},
    {"code": "mr", "name": "Marathi",   "weight": 0.08},
    {"code": "kn", "name": "Kannada",   "weight": 0.07},
    {"code": "gu", "name": "Gujarati",  "weight": 0.07},
    {"code": "pa", "name": "Punjabi",   "weight": 0.06},
    {"code": "ml", "name": "Malayalam", "weight": 0.05},
]
LANG_CODES   = [l["code"]   for l in LANGUAGES]
LANG_WEIGHTS = [l["weight"] for l in LANGUAGES]

NAMES = {
    "hi": ["Raj Kumar","Priya Sharma","Amit Singh","Sunita Devi","Vikram Gupta","Anjali Verma"],
    "ta": ["Murugan Rajan","Lakshmi Subramanian","Karthik Anand","Meena Selvam","Arjun Krishnamurthy"],
    "te": ["Venkat Reddy","Srilakshmi Rao","Ramesh Naidu","Padma Varma","Krishna Prasad"],
    "bn": ["Sourav Das","Priyanka Chatterjee","Debashis Ghosh","Mitali Roy"],
    "mr": ["Mahesh Patil","Sunanda Deshpande","Anil Kale","Shobha Jadhav"],
    "kn": ["Suresh Gowda","Kavitha Murthy","Ravi Shankar","Meena Nagaraj"],
    "gu": ["Haresh Shah","Minal Patel","Bharat Mehta","Hansa Desai"],
    "pa": ["Gurpreet Singh","Harpreet Kaur","Jaswinder Sandhu","Manpreet Brar"],
    "ml": ["Suresh Pillai","Lakshmi Nair","Biju Menon","Sindhu Krishnan"],
}

AGENT_NAMES = ["Priya","Rahul","Sneha","Arjun","Divya","Kiran","Suresh","Meena","Anil","Lakshmi"]
PRODUCTS    = ["Zoho CRM","Zoho Books","Zoho Mail","Zoho Projects","Zoho Desk","Zoho Analytics","Zoho Invoice"]
PLANS       = ["Free","Standard","Professional","Enterprise"]
CATEGORIES  = ["billing","technical_support","account_access","integration","performance"]

# ── Call transcript templates — multi-turn dialogue per language ──────────
CALL_TEMPLATES = {
    "hi": [
        [("Customer","नमस्ते, मेरे {product} में login नहीं हो रहा।"),
         ("Agent","नमस्ते! मैं {agent} हूं। Ticket #{ticket} बना दिया है।"),
         ("Customer","Password सही है फिर भी 'Invalid credentials' error आ रही है।"),
         ("Agent","Browser cache clear करें और incognito mode में try करें।"),
         ("Customer","हां, अब login हो गया! बहुत धन्यवाद।"),
         ("Agent","बढ़िया! कोई और सहायता हो तो हमें कॉल करें।")],
        [("Customer","मेरे {product} से ₹{amount} गलत कटे हैं।"),
         ("Agent","मैं {agent} बोल रहा हूं। Ticket #{ticket} खुल गया है।"),
         ("Customer","Invoice में amount गलत दिख रहा है।"),
         ("Agent","Account verify करने के बाद refund 3-5 दिनों में होगा।"),
         ("Customer","ठीक है, thank you।"),
         ("Agent","आपकी समस्या दर्ज है। जल्द समाधान होगा।")],
    ],
    "ta": [
        [("Customer","வணக்கம், {product}-ல் login ஆகவில்லை."),
         ("Agent","வணக்கம்! நான் {agent}. Ticket #{ticket} தொடங்கப்பட்டது."),
         ("Customer","Password சரியாக உள்ளது, ஆனால் error வருகிறது."),
         ("Agent","Browser cache அழித்து மீண்டும் முயற்சிக்கவும்."),
         ("Customer","சரி, இப்போது login ஆகிறது. நன்றி!"),
         ("Agent","நல்லது! வேறு உதவி தேவையா?")],
        [("Customer","{product}-ல் ₹{amount} தவறாக வசூலிக்கப்பட்டது."),
         ("Agent","நான் {agent}. Ticket #{ticket} திறக்கப்பட்டது."),
         ("Customer","Invoice தவறாக உள்ளது, சரிசெய்யவும்."),
         ("Agent","Account சரிபார்த்த பின் 3-5 நாட்களில் திரும்ப வழங்கப்படும்."),
         ("Customer","சரி, நன்றி."),
         ("Agent","விரைவில் தீர்வு வழங்கப்படும்.")],
    ],
    "te": [
        [("Customer","నమస్కారం, {product}లో login కావడం లేదు."),
         ("Agent","నమస్కారం! నేను {agent}. Ticket #{ticket} తెరవబడింది."),
         ("Customer","Password సరైనది, కానీ error వస్తోంది."),
         ("Agent","Browser cache clear చేసి మళ్ళీ try చేయండి."),
         ("Customer","ఇప్పుడు login అయింది. ధన్యవాదాలు!"),
         ("Agent","సంతోషం! మరో సహాయం అవసరమా?")],
    ],
    "bn": [
        [("Customer","নমস্কার, {product}-এ লগইন হচ্ছে না।"),
         ("Agent","নমস্কার! আমি {agent}। Ticket #{ticket} খোলা হয়েছে।"),
         ("Customer","পাসওয়ার্ড ঠিক আছে কিন্তু error আসছে।"),
         ("Agent","Browser cache clear করুন এবং incognito-তে চেষ্টা করুন।"),
         ("Customer","হ্যাঁ, এখন লগইন হচ্ছে। ধন্যবাদ!"),
         ("Agent","ভালো! অন্য কোনো সাহায্য দরকার?")],
    ],
    "mr": [
        [("Customer","नमस्कार, {product} मध्ये login होत नाही।"),
         ("Agent","नमस्कार! मी {agent} बोलतोय। Ticket #{ticket} उघडला आहे।"),
         ("Customer","पासवर्ड बरोबर आहे, तरी error येतो।"),
         ("Agent","Browser cache clear करा आणि पुन्हा try करा।"),
         ("Customer","हो, आता login झाले। धन्यवाद!"),
         ("Agent","छान! इतर काही मदत हवी का?")],
    ],
    "kn": [
        [("Customer","ನಮಸ್ಕಾರ, {product}ನಲ್ಲಿ login ಆಗುತ್ತಿಲ್ಲ."),
         ("Agent","ನಮಸ್ಕಾರ! ನಾನು {agent}. Ticket #{ticket} ತೆರೆಯಲಾಗಿದೆ."),
         ("Customer","Password ಸರಿ ಇದೆ, ಆದರೆ error ಬರುತ್ತಿದೆ."),
         ("Agent","Browser cache clear ಮಾಡಿ ಮತ್ತೆ try ಮಾಡಿ."),
         ("Customer","ಹೌದು, ಈಗ login ಆಯಿತು. ಧನ್ಯವಾದ!"),
         ("Agent","ಒಳ್ಳೆಯದು! ಬೇರೆ ಸಹಾಯ ಬೇಕಾ?")],
    ],
    "gu": [
        [("Customer","નમસ્તે, {product}માં login નથી થઈ રહ્યું."),
         ("Agent","નમસ્તે! હું {agent} છું. Ticket #{ticket} ખોલ્યું છે."),
         ("Customer","Password સાચો છે છતાં error આવે છે."),
         ("Agent","Browser cache clear કરો અને ફરી try કરો."),
         ("Customer","હા, હવે login થઈ ગયું. આભાર!"),
         ("Agent","સારું! બીજી મદદ જોઈએ?")],
    ],
    "pa": [
        [("Customer","ਸਤ ਸ੍ਰੀ ਅਕਾਲ, {product} ਵਿੱਚ login ਨਹੀਂ ਹੋ ਰਿਹਾ."),
         ("Agent","ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ {agent} ਹਾਂ. Ticket #{ticket} ਖੋਲ੍ਹਿਆ ਗਿਆ."),
         ("Customer","ਪਾਸਵਰਡ ਠੀਕ ਹੈ ਪਰ error ਆ ਰਹੀ ਹੈ."),
         ("Agent","Browser cache clear ਕਰੋ ਅਤੇ ਦੁਬਾਰਾ try ਕਰੋ."),
         ("Customer","ਹਾਂ, ਹੁਣ login ਹੋ ਗਿਆ. ਧੰਨਵਾਦ!"),
         ("Agent","ਚੰਗਾ! ਕੋਈ ਹੋਰ ਮਦਦ ਚਾਹੀਦੀ?")],
    ],
    "ml": [
        [("Customer","നമസ്കാരം, {product}ൽ login ആകുന്നില്ല."),
         ("Agent","നമസ്കാരം! ഞാൻ {agent}. Ticket #{ticket} തുറന്നിട്ടുണ്ട്."),
         ("Customer","Password ശരിയാണ്, പക്ഷേ error വരുന്നു."),
         ("Agent","Browser cache clear ചെയ്ത് വീണ്ടും try ചെയ്യൂ."),
         ("Customer","ശരി, ഇപ്പോൾ login ആയി. നന്ദി!"),
         ("Agent","നന്നായി! മറ്റ് സഹായം വേണോ?")],
    ],
}

# ── Email templates — customer message + support reply per language ────────
EMAIL_CUSTOMER_TMPL = {
    "hi": "നमस्ते,\n{product} में login नहीं हो रहा। कृपया सहायता करें।\n- {name}",
    "ta": "வணக்கம்,\n{product}-ல் login ஆகவில்லை. தயவுசெய்து உதவுங்கள்.\n- {name}",
    "te": "నమస్కారం,\n{product}లో login కావడం లేదు. దయచేసి సహాయం చేయండి.\n- {name}",
    "bn": "নমস্কার,\n{product}-এ লগইন হচ্ছে না। সাহায্য করুন।\n- {name}",
    "mr": "नमस्कार,\n{product} मध्ये login होत नाही. मदत करा.\n- {name}",
    "kn": "ನಮಸ್ಕಾರ,\n{product}ನಲ್ಲಿ login ಆಗುತ್ತಿಲ್ಲ. ಸಹಾಯ ಮಾಡಿ.\n- {name}",
    "gu": "નમસ્તે,\n{product}માં login નથી થઈ રહ્યું. મદદ કરો.\n- {name}",
    "pa": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ,\n{product} ਵਿੱਚ login ਨਹੀਂ ਹੋ ਰਿਹਾ. ਮਦਦ ਕਰੋ.\n- {name}",
    "ml": "നമസ്കാരം,\n{product}ൽ login ആകുന്നില്ല. സഹായിക്കൂ.\n- {name}",
}
EMAIL_SUPPORT_TMPL = {
    "hi": "नमस्ते {name},\nTICKET ID: #{ticket}. Browser cache clear करें। 24 घंटे में समाधान।\n- Zoho Support",
    "ta": "வணக்கம் {name},\nTICKET ID: #{ticket}. Browser cache அழிக்கவும். 24 மணிக்கு தீர்வு.\n- Zoho Support",
    "te": "నమస్కారం {name},\nTICKET ID: #{ticket}. Browser cache clear చేయండి. 24 గంటల్లో పరిష్కారం.\n- Zoho Support",
    "bn": "নমস্কার {name},\nTICKET ID: #{ticket}. Browser cache clear করুন। 24 ঘণ্টার মধ্যে সমাধান।\n- Zoho Support",
    "mr": "नमस्कार {name},\nTICKET ID: #{ticket}. Browser cache clear करा. 24 तासांत उपाय.\n- Zoho Support",
    "kn": "ನಮಸ್ಕಾರ {name},\nTICKET ID: #{ticket}. Browser cache clear ಮಾಡಿ. 24 ಗಂಟೆಯಲ್ಲಿ ಪರಿಹಾರ.\n- Zoho Support",
    "gu": "નમસ્તે {name},\nTICKET ID: #{ticket}. Browser cache clear કરો. 24 કલાકમાં ઉકેલ.\n- Zoho Support",
    "pa": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ {name},\nTICKET ID: #{ticket}. Browser cache clear ਕਰੋ. 24 ਘੰਟੇ ਵਿੱਚ ਹੱਲ.\n- Zoho Support",
    "ml": "നമസ്കാരം {name},\nTICKET ID: #{ticket}. Browser cache clear ചെയ്യൂ. 24 മണിക്കൂറിൽ പരിഹാരം.\n- Zoho Support",
}

# ── Follow-up email templates — incoming emails that trigger the AI agent ──
FOLLOWUP_TEMPLATES = {
    "hi": ("Re: {product} — Ticket #{ticket}",
           "नमस्ते,\nकल {agent} जी से call पर बात हुई थी (Ticket #{ticket})।\nसमस्या कुछ दिन ठीक रही, "
           "लेकिन अब फिर 'Session expired' error आ रही है।\nकृपया जल्दी सहायता करें।\n- {first_name}"),
    "ta": ("Re: {product} — Ticket #{ticket}",
           "வணக்கம்,\nகடந்த வாரம் {agent} அவர்களிடம் call பேசினோம் (Ticket #{ticket}).\n"
           "சில நாட்கள் சரியாக இருந்தது, ஆனால் இப்போது மீண்டும் 'Session expired' பிழை வருகிறது.\n"
           "தயவுசெய்து விரைவில் உதவுங்கள்.\n- {first_name}"),
    "te": ("Re: {product} — Ticket #{ticket}",
           "నమస్కారం,\nగత వారం {agent} తో call చేసాం (Ticket #{ticket}).\n"
           "కొన్ని రోజులు సరిగ్గా పని చేసింది, కానీ ఇప్పుడు మళ్ళీ error వస్తోంది.\n"
           "దయచేసి త్వరగా సహాయం చేయండి.\n- {first_name}"),
    "bn": ("Re: {product} — Ticket #{ticket}",
           "নমস্কার,\nগত সপ্তাহে {agent}-এর সাথে call করেছিলাম (Ticket #{ticket})।\n"
           "কয়েক দিন ঠিক ছিল, কিন্তু এখন আবার error আসছে।\n"
           "দয়া করে দ্রুত সাহায্য করুন।\n- {first_name}"),
    "mr": ("Re: {product} — Ticket #{ticket}",
           "नमस्कार,\nकाल {agent} यांच्याशी call केली होती (Ticket #{ticket}).\n"
           "काही दिवस ठीक होते, पण आता पुन्हा error येत आहे.\n"
           "कृपया लवकर मदत करा.\n- {first_name}"),
    "kn": ("Re: {product} — Ticket #{ticket}",
           "ನಮಸ್ಕಾರ,\nಕಳೆದ ವಾರ {agent} ಅವರೊಂದಿಗೆ call ಮಾಡಿದ್ದೆ (Ticket #{ticket}).\n"
           "ಕೆಲವು ದಿನ ಸರಿಯಾಗಿ ಕೆಲಸ ಮಾಡಿತು, ಆದರೆ ಈಗ ಮತ್ತೆ error ಬರುತ್ತಿದೆ.\n"
           "ದಯವಿಟ್ಟು ತ್ವರಿತವಾಗಿ ಸಹಾಯ ಮಾಡಿ.\n- {first_name}"),
    "gu": ("Re: {product} — Ticket #{ticket}",
           "નમસ્તે,\nગત અઠવાડિયે {agent} સાથે call કર્યો હતો (Ticket #{ticket}).\n"
           "થોડા દિવસ ઠીક હતું, પણ હવે ફરી error આવે છે.\n"
           "કૃપા કરીને જલ્દી મદદ કરો.\n- {first_name}"),
    "pa": ("Re: {product} — Ticket #{ticket}",
           "ਸਤ ਸ੍ਰੀ ਅਕਾਲ,\nਪਿਛਲੇ ਹਫ਼ਤੇ {agent} ਨਾਲ call ਕੀਤੀ ਸੀ (Ticket #{ticket}).\n"
           "ਕੁਝ ਦਿਨ ਠੀਕ ਰਿਹਾ, ਪਰ ਹੁਣ ਫਿਰ error ਆ ਰਹੀ ਹੈ.\n"
           "ਕਿਰਪਾ ਜਲਦੀ ਮਦਦ ਕਰੋ.\n- {first_name}"),
    "ml": ("Re: {product} — Ticket #{ticket}",
           "നമസ്കാരം,\nകഴിഞ്ഞ ആഴ്ച {agent} ഉമായി call ചെയ്തിരുന്നു (Ticket #{ticket}).\n"
           "ഏതാനും ദിവസം ശരിയായി പ്രവർത്തിച്ചു, എന്നാൽ ഇപ്പോൾ വീണ്ടും error വരുന്നു.\n"
           "ദയവായി വേഗം സഹായിക്കൂ.\n- {first_name}"),
}
