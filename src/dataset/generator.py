"""
Synthetic Multilingual Customer Email Dataset Generator
Generates 100K customer profiles with realistic email threads
across 9 Indian regional languages for Zoho product support.
"""

import random
import json
import uuid
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass, asdict, field
from typing import List, Optional
import yaml

# ─────────────────────────────────────────────────────────────────────────────
# Multilingual template corpus (representative phrases per language)
# ─────────────────────────────────────────────────────────────────────────────

TEMPLATES = {
    "hi": {  # Hindi
        "greeting": [
            "नमस्ते,", "नमस्कार,", "प्रिय सहायता टीम,"
        ],
        "closing": [
            "धन्यवाद,", "सादर,", "आपका विश्वासी,"
        ],
        "issue": {
            "billing": [
                "मुझे {product} के बिल में एक समस्या आई है। मेरे खाते से ₹{amount} काटे गए हैं, "
                "लेकिन मुझे कोई रसीद नहीं मिली।",
                "पिछले महीने की इनवॉइस गलत लग रही है। क्या आप इसे जाँच सकते हैं?",
                "मेरी सदस्यता रद्द हो गई है, लेकिन फिर भी शुल्क काटा जा रहा है।"
            ],
            "technical_support": [
                "{product} में लॉगिन नहीं हो रहा है। पासवर्ड सही है, फिर भी त्रुटि आ रही है।",
                "डेटा सिंक नहीं हो रहा। कृपया तुरंत सहायता करें।",
                "{product} बहुत धीरे चल रहा है। पेज लोड होने में 30 सेकंड लग रहे हैं।"
            ],
            "account_access": [
                "मेरा खाता लॉक हो गया है। कृपया इसे अनलॉक करें।",
                "दो-कारक प्रमाणीकरण काम नहीं कर रहा।",
                "मैं अपना पासवर्ड भूल गया हूँ और रीसेट लिंक नहीं आ रहा।"
            ],
            "feature_request": [
                "क्या {product} में हिंदी भाषा का समर्थन जोड़ा जा सकता है?",
                "रिपोर्ट को PDF में निर्यात करने की सुविधा चाहिए।",
                "मोबाइल ऐप में ऑफलाइन मोड की आवश्यकता है।"
            ],
            "integration": [
                "{product} को Tally से जोड़ना है। क्या यह संभव है?",
                "WhatsApp Business के साथ एकीकरण कैसे करें?",
                "GST पोर्टल के साथ स्वचालित सिंक चाहिए।"
            ]
        },
        "response": {
            "billing": [
                "नमस्ते {name} जी,\n\nआपकी समस्या के लिए खेद है। हमने आपके खाते की जाँच की है।\n"
                "₹{amount} का शुल्क {date} को लिया गया था जो {plan} योजना के अंतर्गत है।\n"
                "रसीद आपके पंजीकृत ईमेल पर भेज दी गई है।\n\nधन्यवाद,\nZoho सहायता टीम"
            ],
            "technical_support": [
                "नमस्ते {name} जी,\n\nहम आपकी समस्या समझते हैं। कृपया निम्नलिखित चरणों का पालन करें:\n"
                "1. ब्राउज़र कैश साफ करें\n2. incognito मोड में लॉगिन करें\n"
                "3. यदि समस्या बनी रहे तो हमें स्क्रीनशॉट भेजें\n\nसादर,\nZoho तकनीकी टीम"
            ],
            "general": [
                "नमस्ते {name} जी,\n\nआपसे संपर्क करने के लिए धन्यवाद। हम आपकी समस्या की जाँच कर रहे हैं।\n"
                "24 घंटे के भीतर समाधान प्रदान किया जाएगा।\n\nआपका विश्वासी,\nZoho सहायता"
            ]
        }
    },
    "ta": {  # Tamil
        "greeting": ["வணக்கம்,", "மரியாதையான ஆதரவு குழுவினருக்கு,"],
        "closing": ["நன்றி,", "அன்புடன்,", "மரியாதையுடன்,"],
        "issue": {
            "billing": [
                "{product} பில்லிங்கில் சிக்கல் உள்ளது. ₹{amount} தவறாக வசூலிக்கப்பட்டது.",
                "கடந்த மாத இன்வாய்ஸ் தவறாக உள்ளது. சரிபார்க்க முடியுமா?",
                "சந்தா ரத்து செய்யப்பட்டாலும் கட்டணம் வசூலிக்கப்படுகிறது."
            ],
            "technical_support": [
                "{product}-ல் உள்நுழைய முடியவில்லை. கடவுச்சொல் சரியாக உள்ளது.",
                "தரவு ஒத்திசைவு நடக்கவில்லை. உடனடி உதவி தேவை.",
                "{product} மிகவும் மெதுவாக செயல்படுகிறது."
            ],
            "feature_request": [
                "{product}-ல் தமிழ் மொழி ஆதரவு சேர்க்க முடியுமா?",
                "PDF ஏற்றுமதி அம்சம் தேவை.",
                "மொபைல் ஆப்பில் ஆஃப்லைன் பயன்முறை வேண்டும்."
            ],
            "integration": [
                "{product}-ஐ Tally-உடன் இணைக்க விரும்புகிறேன்.",
                "GST போர்டலுடன் தானியங்கி ஒத்திசைவு தேவை."
            ]
        },
        "response": {
            "general": [
                "வணக்கம் {name},\n\nதொடர்பு கொண்டதற்கு நன்றி. உங்கள் சிக்கலை ஆராய்கிறோம்.\n"
                "24 மணி நேரத்தில் தீர்வு வழங்கப்படும்.\n\nமரியாதையுடன்,\nZoho ஆதரவு"
            ]
        }
    },
    "te": {  # Telugu
        "greeting": ["నమస్కారం,", "గౌరవమైన సపోర్ట్ టీమ్‌కు,"],
        "closing": ["ధన్యవాదాలు,", "మీ విశ్వాసంగా,"],
        "issue": {
            "billing": [
                "{product} బిల్లింగ్‌లో సమస్య ఉంది. ₹{amount} తప్పుగా వసూలు చేయబడింది.",
                "గత నెల ఇన్వాయిస్ తప్పుగా ఉంది. దయచేసి తనిఖీ చేయగలరా?",
                "సభ్యత్వం రద్దు అయినా ఛార్జ్ చేయబడుతోంది."
            ],
            "technical_support": [
                "{product}లో లాగిన్ కావడం లేదు. పాస్‌వర్డ్ సరైనది.",
                "డేటా సింక్ అవుట్ అవడం లేదు. వెంటనే సహాయం చేయండి.",
                "{product} చాలా నెమ్మదిగా పని చేస్తోంది."
            ],
            "feature_request": [
                "{product}లో తెలుగు భాష మద్దతు జోడించగలరా?",
                "PDF ఎగుమతి ఫీచర్ కావాలి."
            ],
            "integration": [
                "{product}ను Tally తో అనుసంధానించాలనుకుంటున్నాను."
            ]
        },
        "response": {
            "general": [
                "నమస్కారం {name},\n\nమీ సమస్యను పరిశీలిస్తున్నాం. 24 గంటల్లో పరిష్కారం అందిస్తాం.\n\nధన్యవాదాలు,\nZoho సపోర్ట్"
            ]
        }
    },
    "bn": {  # Bengali
        "greeting": ["নমস্কার,", "শ্রদ্ধেয় সাপোর্ট টিম,"],
        "closing": ["ধন্যবাদ,", "আন্তরিকভাবে,"],
        "issue": {
            "billing": [
                "{product} বিলিংয়ে সমস্যা আছে। ₹{amount} ভুলভাবে কাটা হয়েছে।",
                "গত মাসের ইনভয়েস ভুল মনে হচ্ছে। একটু দেখবেন?",
                "সাবস্ক্রিপশন বাতিল হলেও চার্জ করা হচ্ছে।"
            ],
            "technical_support": [
                "{product}-এ লগইন হচ্ছে না। পাসওয়ার্ড ঠিক আছে।",
                "ডেটা সিঙ্ক হচ্ছে না। দ্রুত সাহায্য দরকার।",
                "{product} অনেক ধীরে চলছে।"
            ],
            "feature_request": [
                "{product}-এ বাংলা ভাষার সাপোর্ট যোগ করুন।",
                "PDF এক্সপোর্ট ফিচার দরকার।"
            ],
            "integration": [
                "{product}-কে Tally-এর সাথে সংযুক্ত করতে চাই।"
            ]
        },
        "response": {
            "general": [
                "নমস্কার {name},\n\nযোগাযোগ করার জন্য ধন্যবাদ। আপনার সমস্যাটি পরীক্ষা করছি।\n24 ঘণ্টার মধ্যে সমাধান দেওয়া হবে।\n\nধন্যবাদ,\nZoho সাপোর্ট"
            ]
        }
    },
    "mr": {  # Marathi
        "greeting": ["नमस्कार,", "आदरणीय सहाय्य संघ,"],
        "closing": ["धन्यवाद,", "आपला विश्वासू,"],
        "issue": {
            "billing": [
                "{product} बिलिंगमध्ये समस्या आहे। ₹{amount} चुकीचे कापले गेले.",
                "गेल्या महिन्याची इनव्हॉइस चुकीची वाटते. तपासता येईल का?",
                "सदस्यत्व रद्द झाले तरी शुल्क आकारले जात आहे."
            ],
            "technical_support": [
                "{product} मध्ये लॉगिन होत नाही. पासवर्ड योग्य आहे.",
                "डेटा सिंक होत नाही. तातडीने मदत हवी.",
                "{product} खूप हळू चालत आहे."
            ],
            "feature_request": [
                "{product} मध्ये मराठी भाषेचा आधार जोडा.",
                "PDF निर्यात वैशिष्ट्य हवे आहे."
            ],
            "integration": [
                "{product} Tally शी जोडायचे आहे."
            ]
        },
        "response": {
            "general": [
                "नमस्कार {name},\n\nसंपर्क केल्याबद्दल धन्यवाद. आपली समस्या तपासत आहोत.\n24 तासांत उपाय दिला जाईल.\n\nधन्यवाद,\nZoho सहाय्य"
            ]
        }
    },
    "kn": {  # Kannada
        "greeting": ["ನಮಸ್ಕಾರ,", "ಗೌರವಾನ್ವಿತ ಬೆಂಬಲ ತಂಡಕ್ಕೆ,"],
        "closing": ["ಧನ್ಯವಾದಗಳು,", "ವಿಶ್ವಾಸದಿಂದ,"],
        "issue": {
            "billing": [
                "{product} ಬಿಲ್ಲಿಂಗ್‌ನಲ್ಲಿ ಸಮಸ್ಯೆ ಇದೆ. ₹{amount} ತಪ್ಪಾಗಿ ಕಡಿತಗೊಳಿಸಲಾಗಿದೆ.",
                "ಕಳೆದ ತಿಂಗಳ ಇನ್‌ವಾಯ್ಸ್ ತಪ್ಪಾಗಿದೆ. ಪರಿಶೀಲಿಸಲು ಸಾಧ್ಯವೇ?",
                "ಸಬ್‌ಸ್ಕ್ರಿಪ್ಷನ್ ರದ್ದಾಗಿದ್ದರೂ ಶುಲ್ಕ ವಿಧಿಸಲಾಗುತ್ತಿದೆ."
            ],
            "technical_support": [
                "{product}ನಲ್ಲಿ ಲಾಗಿನ್ ಆಗುತ್ತಿಲ್ಲ. ಪಾಸ್‌ವರ್ಡ್ ಸರಿಯಾಗಿದೆ.",
                "ಡೇಟಾ ಸಿಂಕ್ ಆಗುತ್ತಿಲ್ಲ. ತಕ್ಷಣ ಸಹಾಯ ಬೇಕು.",
                "{product} ತುಂಬಾ ನಿಧಾನವಾಗಿ ಕೆಲಸ ಮಾಡುತ್ತಿದೆ."
            ],
            "feature_request": [
                "{product}ನಲ್ಲಿ ಕನ್ನಡ ಭಾಷಾ ಬೆಂಬಲ ಸೇರಿಸಿ.",
                "PDF ರಫ್ತು ವೈಶಿಷ್ಟ್ಯ ಬೇಕು."
            ],
            "integration": [
                "{product} ಅನ್ನು Tally ಜೊತೆ ಸಂಯೋಜಿಸಲು ಬಯಸುತ್ತೇನೆ."
            ]
        },
        "response": {
            "general": [
                "ನಮಸ್ಕಾರ {name},\n\nಸಂಪರ್ಕಿಸಿದ್ದಕ್ಕಾಗಿ ಧನ್ಯವಾದಗಳು. ನಿಮ್ಮ ಸಮಸ್ಯೆಯನ್ನು ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೇವೆ.\n24 ಗಂಟೆಯೊಳಗೆ ಪರಿಹಾರ ನೀಡಲಾಗುವುದು.\n\nಧನ್ಯವಾದಗಳು,\nZoho ಬೆಂಬಲ"
            ]
        }
    },
    "gu": {  # Gujarati
        "greeting": ["નમસ્તે,", "આદરણીય સહાય ટીમ,"],
        "closing": ["આભાર,", "આપનો વિશ્વાસુ,"],
        "issue": {
            "billing": [
                "{product} બિલિંગમાં સમસ્યા છે. ₹{amount} ખોટી રીતે કપાઈ ગઈ.",
                "ગત મહિનાની ઇન્વૉઇસ ખોટી લાગે છે. તપાસી શકો?",
                "સબ્સ્ક્રિપ્શન રદ થઈ ગઈ છે, છતાં ચાર્જ થઈ રહ્યો છે."
            ],
            "technical_support": [
                "{product}માં લૉગિન થઈ રહ્યું નથી. પાસવર્ડ સાચો છે.",
                "ડેટા સિંક નથી થઈ રહ્યો. તાત્કાલિક મદદ જોઈએ.",
                "{product} ઘણું ધીમું ચાલે છે."
            ],
            "feature_request": [
                "{product}માં ગુજરાતી ભાષાનો આધાર ઉમેરો.",
                "PDF નિકાસ સુવિધા જોઈએ."
            ],
            "integration": [
                "{product}ને Tally સાથે જોડવું છે."
            ]
        },
        "response": {
            "general": [
                "નમસ્તે {name},\n\nસંપર્ક કરવા બદલ આભાર. તમારી સમસ્યા તપાસી રહ્યા છીએ.\n24 કલાકમાં ઉકેલ આપવામાં આવશે.\n\nઆભાર,\nZoho સહાય"
            ]
        }
    },
    "pa": {  # Punjabi
        "greeting": ["ਸਤ ਸ੍ਰੀ ਅਕਾਲ,", "ਸਤਿਕਾਰਯੋਗ ਸਹਾਇਤਾ ਟੀਮ,"],
        "closing": ["ਧੰਨਵਾਦ,", "ਤੁਹਾਡਾ ਵਿਸ਼ਵਾਸੂ,"],
        "issue": {
            "billing": [
                "{product} ਬਿਲਿੰਗ ਵਿੱਚ ਸਮੱਸਿਆ ਹੈ। ₹{amount} ਗਲਤ ਕੱਟੇ ਗਏ।",
                "ਪਿਛਲੇ ਮਹੀਨੇ ਦਾ ਇਨਵੌਇਸ ਗਲਤ ਲੱਗਦਾ ਹੈ। ਕੀ ਤੁਸੀਂ ਜਾਂਚ ਕਰ ਸਕਦੇ ਹੋ?",
                "ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਰੱਦ ਹੋ ਗਈ ਪਰ ਚਾਰਜ ਹੋ ਰਿਹਾ ਹੈ।"
            ],
            "technical_support": [
                "{product} ਵਿੱਚ ਲੌਗਇਨ ਨਹੀਂ ਹੋ ਰਿਹਾ।",
                "ਡੇਟਾ ਸਿੰਕ ਨਹੀਂ ਹੋ ਰਿਹਾ। ਫ਼ੌਰੀ ਮਦਦ ਚਾਹੀਦੀ ਹੈ।",
                "{product} ਬਹੁਤ ਹੌਲੀ ਚੱਲ ਰਿਹਾ ਹੈ।"
            ],
            "feature_request": [
                "{product} ਵਿੱਚ ਪੰਜਾਬੀ ਭਾਸ਼ਾ ਦਾ ਸਮਰਥਨ ਜੋੜੋ।"
            ],
            "integration": [
                "{product} ਨੂੰ Tally ਨਾਲ ਜੋੜਨਾ ਹੈ।"
            ]
        },
        "response": {
            "general": [
                "ਸਤ ਸ੍ਰੀ ਅਕਾਲ {name},\n\nਸੰਪਰਕ ਕਰਨ ਦਾ ਧੰਨਵਾਦ। ਤੁਹਾਡੀ ਸਮੱਸਿਆ ਦੀ ਜਾਂਚ ਕਰ ਰਹੇ ਹਾਂ।\n24 ਘੰਟਿਆਂ ਵਿੱਚ ਹੱਲ ਦਿੱਤਾ ਜਾਵੇਗਾ।\n\nਧੰਨਵਾਦ,\nZoho ਸਹਾਇਤਾ"
            ]
        }
    },
    "ml": {  # Malayalam
        "greeting": ["നമസ്കാരം,", "ബഹുമാനപ്പെട്ട സപ്പോർട്ട് ടീം,"],
        "closing": ["നന്ദി,", "ആദരവോടെ,"],
        "issue": {
            "billing": [
                "{product} ബില്ലിംഗിൽ പ്രശ്നമുണ്ട്. ₹{amount} തെറ്റായി ഈടാക്കി.",
                "കഴിഞ്ഞ മാസത്തെ ഇൻവോയ്‌സ് തെറ്റായതാണ്. ദയവായി പരിശോധിക്കുക.",
                "സബ്‌സ്‌ക്രിപ്‌ഷൻ റദ്ദ് ചെയ്‌തിട്ടും ചാർജ് ഈടാക്കുന്നു."
            ],
            "technical_support": [
                "{product}ൽ ലോഗിൻ ആകുന്നില്ല. പാസ്‌വേഡ് ശരിയാണ്.",
                "ഡാറ്റ സിങ്ക് ആകുന്നില്ല. അടിയന്തിര സഹായം വേണം.",
                "{product} വളരെ സ്ലോ ആണ്."
            ],
            "feature_request": [
                "{product}ൽ മലയാളം ഭാഷ പിന്തുണ ചേർക്കുക.",
                "PDF എക്‌സ്‌പോർട്ട് ഫീച്ചർ വേണം."
            ],
            "integration": [
                "{product} Tally-യോട് സംയോജിപ്പിക്കണം."
            ]
        },
        "response": {
            "general": [
                "നമസ്കാരം {name},\n\nബന്ധപ്പെട്ടതിന് നന്ദി. നിങ്ങളുടെ പ്രശ്നം പരിശോധിക്കുന്നു.\n24 മണിക്കൂറിനുള്ളിൽ പരിഹാരം നൽകും.\n\nനന്ദി,\nZoho സപ്പോർട്ട്"
            ]
        }
    }
}

# Regional name banks
NAMES = {
    "hi": ["Raj Kumar", "Priya Sharma", "Amit Singh", "Sunita Devi", "Vikram Gupta",
           "Anjali Verma", "Rahul Yadav", "Kavita Patel", "Suresh Mishra", "Rekha Tiwari"],
    "ta": ["Murugan Rajan", "Lakshmi Subramanian", "Karthik Anand", "Meena Selvam",
           "Arjun Krishnamurthy", "Priya Natarajan", "Senthil Kumar", "Kavitha Raj"],
    "te": ["Venkat Reddy", "Srilakshmi Rao", "Ramesh Naidu", "Padma Varma",
           "Krishna Prasad", "Swathi Devi", "Suresh Raju", "Hema Malini"],
    "bn": ["Sourav Das", "Priyanka Chatterjee", "Debashis Ghosh", "Mitali Roy",
           "Arnab Bose", "Sutapa Mukhopadhyay", "Subir Banerjee", "Ananya Sen"],
    "mr": ["Mahesh Patil", "Sunanda Deshpande", "Anil Kale", "Shobha Jadhav",
           "Ganesh Kulkarni", "Vandana Bhosale", "Dnyaneshwar More", "Sushila Pawar"],
    "kn": ["Suresh Gowda", "Kavitha Murthy", "Ravi Shankar", "Meena Nagaraj",
           "Prasad Rao", "Shanta Bai", "Venkatesh Kumar", "Girija Devi"],
    "gu": ["Haresh Shah", "Minal Patel", "Bharat Mehta", "Hansa Desai",
           "Chirag Joshi", "Rekha Parikh", "Nilesh Trivedi", "Puja Bhatt"],
    "pa": ["Gurpreet Singh", "Harpreet Kaur", "Jaswinder Sandhu", "Manpreet Brar",
           "Balwinder Dhaliwal", "Paramjit Sodhi", "Amarjit Gill", "Simran Grewal"],
    "ml": ["Suresh Pillai", "Lakshmi Nair", "Biju Menon", "Sindhu Krishnan",
           "Arun Kumar", "Priya Chandran", "Rajan Narayanan", "Geetha Varma"]
}

CITIES = {
    "hi": ["Delhi", "Lucknow", "Jaipur", "Agra", "Kanpur", "Varanasi", "Allahabad"],
    "ta": ["Chennai", "Coimbatore", "Madurai", "Salem", "Trichy", "Tirunelveli"],
    "te": ["Hyderabad", "Vijayawada", "Visakhapatnam", "Tirupati", "Warangal"],
    "bn": ["Kolkata", "Durgapur", "Asansol", "Siliguri", "Howrah"],
    "mr": ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad", "Kolhapur"],
    "kn": ["Bengaluru", "Mysuru", "Hubli", "Mangaluru", "Belagavi"],
    "gu": ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Bhavnagar"],
    "pa": ["Amritsar", "Ludhiana", "Jalandhar", "Patiala", "Chandigarh"],
    "ml": ["Thiruvananthapuram", "Kochi", "Kozhikode", "Thrissur", "Kannur"]
}

PRODUCTS = [
    "Zoho CRM", "Zoho Books", "Zoho Mail", "Zoho Projects",
    "Zoho Desk", "Zoho Analytics", "Zoho People", "Zoho Invoice"
]

PLANS = ["Professional", "Enterprise", "Free", "Standard", "Ultimate"]
ISSUE_CATEGORIES = ["billing", "technical_support", "account_access", "feature_request", "integration"]


# ─────────────────────────────────────────────────────────────────────────────
# Data classes
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class EmailMessage:
    message_id: str
    thread_id: str
    timestamp: str
    sender_type: str        # "customer" | "support"
    sender_email: str
    subject: str
    body: str
    language: str
    sentiment: str          # "positive" | "neutral" | "negative"
    intent: str             # issue category


@dataclass
class EmailThread:
    thread_id: str
    customer_id: str
    product: str
    issue_category: str
    priority: str           # "low" | "medium" | "high" | "critical"
    status: str             # "open" | "resolved" | "escalated" | "pending"
    created_at: str
    resolved_at: Optional[str]
    messages: List[EmailMessage] = field(default_factory=list)
    resolution_summary: Optional[str] = None
    csat_score: Optional[int] = None   # 1-5


@dataclass
class Customer:
    customer_id: str
    name: str
    email: str
    phone: str
    city: str
    state: str
    language: str
    language_name: str
    company: str
    plan: str
    account_value_inr: float
    created_date: str
    threads: List[EmailThread] = field(default_factory=list)


# ─────────────────────────────────────────────────────────────────────────────
# Generator
# ─────────────────────────────────────────────────────────────────────────────

class MultilingualDatasetGenerator:
    """
    Generates a synthetic 100K customer dataset with realistic multilingual
    email threads mimicking Zoho customer support interactions.
    """

    def __init__(self, config_path: str = "configs/project_config.yaml"):
        with open(config_path) as f:
            self.config = yaml.safe_load(f)
        self.ds_cfg = self.config["dataset"]

        # Build weighted language list
        self.lang_weights = [
            (lang["code"], lang["weight"])
            for lang in self.ds_cfg["languages"]
        ]
        self.langs = [lw[0] for lw in self.lang_weights]
        self.weights = [lw[1] for lw in self.lang_weights]

    # ── helpers ──────────────────────────────────────────────────────────────

    def _pick_language(self) -> str:
        return random.choices(self.langs, weights=self.weights, k=1)[0]

    def _gen_email(self, name: str, lang: str, domain: str = None) -> str:
        parts = name.lower().split()
        base = ".".join(parts[:2]) if len(parts) >= 2 else parts[0]
        base = base.replace(" ", "")
        num = random.randint(10, 99)
        domains = domain or random.choice(["gmail.com", "yahoo.co.in", "outlook.com", "rediffmail.com"])
        return f"{base}{num}@{domains}"

    def _gen_phone(self) -> str:
        prefix = random.choice(["6", "7", "8", "9"])
        return f"+91 {prefix}" + "".join([str(random.randint(0, 9)) for _ in range(9)])

    def _gen_company(self, lang: str) -> str:
        suffixes = ["Enterprises", "Solutions", "Tech", "Trading", "Services",
                    "Consulting", "Industries", "Associates", "Group", "Ltd"]
        cities = CITIES.get(lang, ["India"])
        city = random.choice(cities).split()[0]
        return f"{city} {random.choice(suffixes)}"

    def _random_date(self, start: datetime, end: datetime) -> datetime:
        delta = end - start
        return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))

    def _get_template(self, lang: str, category: str) -> str:
        lang_tmpl = TEMPLATES.get(lang, TEMPLATES["hi"])
        issues = lang_tmpl.get("issue", {})
        category_issues = issues.get(category, issues.get("technical_support", ["Issue reported."]))
        return random.choice(category_issues)

    def _get_response(self, lang: str, category: str) -> str:
        lang_tmpl = TEMPLATES.get(lang, TEMPLATES["hi"])
        responses = lang_tmpl.get("response", {})
        resp_list = responses.get(category, responses.get("general", ["Thank you for contacting us."]))
        return random.choice(resp_list)

    def _determine_sentiment(self, category: str, thread_idx: int) -> str:
        """Sentiment evolves across thread: starts negative, ends positive."""
        if thread_idx == 0:
            return random.choices(["negative", "neutral"], weights=[0.7, 0.3])[0]
        elif thread_idx == 1:
            return random.choices(["neutral", "negative"], weights=[0.6, 0.4])[0]
        else:
            return random.choices(["positive", "neutral"], weights=[0.6, 0.4])[0]

    def _build_subject(self, product: str, category: str, lang: str) -> str:
        subject_map = {
            "billing": {
                "hi": f"[{product}] बिलिंग संबंधी शिकायत",
                "ta": f"[{product}] பில்லிங் புகார்",
                "te": f"[{product}] బిల్లింగ్ సమస్య",
                "bn": f"[{product}] বিলিং অভিযোগ",
                "mr": f"[{product}] बिलिंग तक्रार",
                "kn": f"[{product}] ಬಿಲ್ಲಿಂಗ್ ದೂರು",
                "gu": f"[{product}] બિલિંગ ફરિયાદ",
                "pa": f"[{product}] ਬਿਲਿੰਗ ਸ਼ਿਕਾਇਤ",
                "ml": f"[{product}] ബില്ലിംഗ് പരാതി"
            },
            "technical_support": {
                "hi": f"[{product}] तकनीकी सहायता अनुरोध",
                "ta": f"[{product}] தொழில்நுட்ப ஆதரவு",
                "te": f"[{product}] సాంకేతిక సహాయం",
                "bn": f"[{product}] প্রযুক্তিগত সহায়তা",
                "mr": f"[{product}] तांत्रिक सहाय्य",
                "kn": f"[{product}] ತಾಂತ್ರಿಕ ಬೆಂಬಲ",
                "gu": f"[{product}] ટેકનિકલ સહાય",
                "pa": f"[{product}] ਤਕਨੀਕੀ ਸਹਾਇਤਾ",
                "ml": f"[{product}] സാങ്കേതിക പിന്തുണ"
            }
        }
        default = f"[{product}] Support Request"
        return subject_map.get(category, {}).get(lang, default)

    # ── core builders ─────────────────────────────────────────────────────────

    def _build_thread(self, customer: dict, thread_num: int) -> EmailThread:
        thread_id = str(uuid.uuid4())
        product = random.choice(PRODUCTS)
        category = random.choice(ISSUE_CATEGORIES)
        lang = customer["language"]
        name = customer["name"]
        amount = random.choice([499, 999, 1999, 2999, 4999, 9999, 14999, 24999])
        plan = random.choice(PLANS)

        priority_weights = {"low": 0.3, "medium": 0.4, "high": 0.2, "critical": 0.1}
        priority = random.choices(
            list(priority_weights.keys()),
            weights=list(priority_weights.values())
        )[0]

        created_at = self._random_date(
            datetime(2023, 1, 1), datetime(2025, 12, 31)
        )
        status = random.choices(
            ["resolved", "open", "escalated", "pending"],
            weights=[0.65, 0.15, 0.10, 0.10]
        )[0]
        resolved_at = None
        if status == "resolved":
            resolved_at = (created_at + timedelta(hours=random.randint(2, 72))).isoformat()

        num_messages = random.randint(
            self.ds_cfg["email_threads_per_customer"]["min"] + 1,
            self.ds_cfg["email_threads_per_customer"]["max"] + 3
        )
        subject = self._build_subject(product, category, lang)
        messages = []
        current_time = created_at

        for i in range(num_messages):
            is_customer = (i % 2 == 0)
            sender_type = "customer" if is_customer else "support"
            sender_email = customer["email"] if is_customer else f"support@zoho.com"

            tmpl = self._get_template(lang, category) if is_customer else self._get_response(lang, category)
            body = tmpl.format(
                name=name.split()[0],
                product=product,
                amount=amount,
                plan=plan,
                date=current_time.strftime("%d %B %Y")
            )

            sentiment = self._determine_sentiment(category, i) if is_customer else "positive"
            current_time += timedelta(hours=random.randint(1, 24))

            messages.append(EmailMessage(
                message_id=str(uuid.uuid4()),
                thread_id=thread_id,
                timestamp=current_time.isoformat(),
                sender_type=sender_type,
                sender_email=sender_email,
                subject=f"{'Re: ' if i > 0 else ''}{subject}",
                body=body,
                language=lang,
                sentiment=sentiment,
                intent=category
            ))

        csat = random.choices([1, 2, 3, 4, 5], weights=[0.05, 0.10, 0.20, 0.35, 0.30])[0] \
            if status == "resolved" else None

        return EmailThread(
            thread_id=thread_id,
            customer_id=customer["customer_id"],
            product=product,
            issue_category=category,
            priority=priority,
            status=status,
            created_at=created_at.isoformat(),
            resolved_at=resolved_at,
            messages=messages,
            csat_score=csat
        )

    def _build_customer(self, idx: int) -> Customer:
        lang = self._pick_language()
        name = random.choice(NAMES.get(lang, NAMES["hi"]))
        city = random.choice(CITIES.get(lang, ["India"]))

        cid = hashlib.md5(f"{idx}{name}{lang}".encode()).hexdigest()[:12].upper()
        customer_dict = {
            "customer_id": cid,
            "name": name,
            "email": self._gen_email(name, lang),
            "language": lang
        }

        num_threads = random.randint(
            self.ds_cfg["email_threads_per_customer"]["min"],
            self.ds_cfg["email_threads_per_customer"]["max"]
        )

        lang_info = next(l for l in self.ds_cfg["languages"] if l["code"] == lang)
        created_date = self._random_date(datetime(2020, 1, 1), datetime(2024, 1, 1))

        customer = Customer(
            customer_id=cid,
            name=name,
            email=customer_dict["email"],
            phone=self._gen_phone(),
            city=city,
            state=city,
            language=lang,
            language_name=lang_info["name"],
            company=self._gen_company(lang),
            plan=random.choice(PLANS),
            account_value_inr=round(random.uniform(999, 250000), 2),
            created_date=created_date.isoformat(),
            threads=[self._build_thread(customer_dict, t) for t in range(num_threads)]
        )
        return customer

    # ── public API ────────────────────────────────────────────────────────────

    def generate(self, n: int = 100_000, output_dir: str = "data/synthetic",
                 batch_size: int = 1000) -> dict:
        """
        Generate n customers. Writes:
          • customers.jsonl          – one customer per line
          • emails_flat.jsonl        – one email message per line (for RAG indexing)
          • dataset_stats.json       – summary statistics
        """
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)

        stats = {
            "total_customers": 0,
            "total_threads": 0,
            "total_messages": 0,
            "language_distribution": {},
            "category_distribution": {},
            "status_distribution": {},
            "avg_csat": 0.0,
            "csat_scores": []
        }

        print(f"Generating {n:,} customers …")
        with open(out / "customers.jsonl", "w", encoding="utf-8") as cfile, \
             open(out / "emails_flat.jsonl", "w", encoding="utf-8") as efile:

            for i in range(n):
                customer = self._build_customer(i)
                cfile.write(json.dumps(asdict(customer), ensure_ascii=False) + "\n")

                # Update stats
                stats["total_customers"] += 1
                stats["language_distribution"][customer.language] = \
                    stats["language_distribution"].get(customer.language, 0) + 1

                for thread in customer.threads:
                    stats["total_threads"] += 1
                    stats["category_distribution"][thread.issue_category] = \
                        stats["category_distribution"].get(thread.issue_category, 0) + 1
                    stats["status_distribution"][thread.status] = \
                        stats["status_distribution"].get(thread.status, 0) + 1
                    if thread.csat_score:
                        stats["csat_scores"].append(thread.csat_score)

                    for msg in thread.messages:
                        stats["total_messages"] += 1
                        flat = {
                            "message_id": msg.message_id,
                            "thread_id": msg.thread_id,
                            "customer_id": customer.customer_id,
                            "customer_name": customer.name,
                            "customer_lang": customer.language,
                            "product": thread.product,
                            "issue_category": thread.issue_category,
                            "timestamp": msg.timestamp,
                            "sender_type": msg.sender_type,
                            "subject": msg.subject,
                            "body": msg.body,
                            "language": msg.language,
                            "sentiment": msg.sentiment,
                            "intent": msg.intent
                        }
                        efile.write(json.dumps(flat, ensure_ascii=False) + "\n")

                if (i + 1) % batch_size == 0:
                    pct = (i + 1) / n * 100
                    print(f"  {i+1:>7,} / {n:,} ({pct:.1f}%) — "
                          f"threads: {stats['total_threads']:,}, "
                          f"messages: {stats['total_messages']:,}")

        if stats["csat_scores"]:
            stats["avg_csat"] = round(sum(stats["csat_scores"]) / len(stats["csat_scores"]), 2)
        del stats["csat_scores"]  # Too large to store

        with open(out / "dataset_stats.json", "w") as f:
            json.dump(stats, f, indent=2)

        print(f"\nDataset complete:")
        print(f"  Customers : {stats['total_customers']:>10,}")
        print(f"  Threads   : {stats['total_threads']:>10,}")
        print(f"  Messages  : {stats['total_messages']:>10,}")
        print(f"  Avg CSAT  : {stats['avg_csat']}")
        return stats


if __name__ == "__main__":
    gen = MultilingualDatasetGenerator()
    gen.generate(n=100_000)
