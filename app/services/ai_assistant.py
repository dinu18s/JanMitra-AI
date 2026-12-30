import json
import re
from typing import Any, Optional
import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app.models import ChatConversation, ConversationMessage, GovernmentScheme, ServiceCase
from app.services.checklist_service import generate_or_sync_checklist
from app.services.eligibility_engine import DISCLAIMER_TEXT, evaluate_eligibility, get_scheme_questions
from app.services.rag_service import retrieve_rag_context


LANGUAGE_NAMES = {
    "en": "English",
    "te": "Telugu (తెలుగు)",
    "hi": "Hindi (हिन्दी)",
    "ta": "Tamil (தமிழ்)",
    "kn": "Kannada (ಕನ್ನಡ)",
    "ml": "Malayalam (മലയാളം)",
    "mr": "Marathi (मराठी)",
    "bn": "Bengali (বাংলা)",
}

# Localized templates for key conversational milestones across all 8 supported Indian languages
LOCALIZED_PHRASES: dict[str, dict[str, str]] = {
    "en": {
        "greeting_match": "I can help you explore **{scheme}**.",
        "ask_state": "Which state or union territory are you studying or residing in?",
        "ask_income": "What is your approximate annual family income bracket (e.g., Below 1 Lakh, Below 2.5 Lakh, 2.5–5 Lakh)?",
        "ask_occupation": "What is your current occupation (e.g., student, farmer, job seeker, senior citizen)?",
        "ask_age": "Which age group are you in (e.g., 18-25, 26-40, 41-59, or 60+)?",
        "ask_land": "Does your family hold cultivable agricultural land in official land records (Yes/No)?",
        "ask_education": "What is your current education level (e.g., Intermediate, Diploma, B.Tech, Degree, Postgraduate)?",
        "ask_student": "Are you currently enrolled in a recognized college or school (Yes/No)?",
        "noise_prompt": "I noticed low audio clarity or background noise in that voice input (\"{text}\"). Could you please edit the text above or repeat clearly?",
        "unrelated": "I am **AI for Citizen**, dedicated specifically to Indian government welfare schemes, eligibility guidance, document checklists, and application steps. I cannot answer unrelated topics. Please ask me about scholarships, farmer schemes, pensions, health, housing, or jobs!",
        "unsupported": "I could not find an **administrator-approved scheme** matching \"{query}\" in our verified knowledge base. To avoid giving inaccurate details, I never invent scheme rules. You can browse our verified categories or request **Human Assistance** below.",
        "ambiguous_elig": "To guide you accurately on eligibility, I need a few details such as the scheme you're interested in, your state, and relevant profile information. Note: This platform provides informational guidance only and does **not** make official government eligibility decisions.",
        "ready_summary": "Based on the details you shared, **{scheme}** appears to be a **{status}** (informational guidance only — not an official decision).\n\n**Key Required Documents:** {docs}.\n\nYou can now open the personalized **Document Checklist** or **Application Guidance** below.",
        "lang_switched": "Language switched to **English**. Continuing your service guidance from where we left off.",
    },
    "te": {
        "greeting_match": "మీరు **{scheme}** గురించి వివరాలు తెలుసుకోవడానికి నేను సహాయం చేయగలను.",
        "ask_state": "మీరు ఏ రాష్ట్రంలో (State) చదువుతున్నారు లేదా నివసిస్తున్నారు?",
        "ask_income": "మీ కుటుంబ వార్షిక ఆదాయం (Annual Family Income) ఎంత ఉంటుంది? (ఉదా: 1 లక్ష లోపు, 2.5 లక్షల లోపు)",
        "ask_occupation": "మీ ప్రస్తుత వృత్తి ఏమిటి? (విద్యార్థి, రైతు, ఉద్యోగ అన్వేషకుడు, సీనియర్ సిటిజన్)",
        "ask_age": "మీ వయస్సు వర్గం ఏమిటి? (ఉదా: 18-25, 26-40, 60+)",
        "ask_land": "మీ కుటుంబానికి వ్యవసాయ భూమి (పట్టాదారు పాస్‌బుక్) ఉందా? (అవును / కాదు)",
        "ask_education": "మీరు ప్రస్తుతం ఏ కోర్సు లేదా చదువు చదువుతున్నారు? (ఉదా: B.Tech, డిగ్రీ, డిప్లొమా)",
        "ask_student": "మీరు ప్రస్తుతం గుర్తింపు పొందిన కళాశాల లేదా పాఠశాలలో చదువుతున్నారా? (అవును / కాదు)",
        "noise_prompt": "మీ వాయిస్ రికార్డింగ్‌లో బ్యాక్‌గ్రౌండ్ శబ్దం ఎక్కువగా ఉంది లేదా స్పష్టత తక్కువగా ఉంది (\"{text}\"). దయచేసి టెక్స్ట్‌ను సరిచేసి మళ్ళీ పంపండి లేదా స్పష్టంగా మాట్లాడండి.",
        "unrelated": "నేను **AI for Citizen** సహాయకుడిని. నేను భారత ప్రభుత్వ పథకాలు, అర్హత మార్గదర్శనం, డాక్యుమెంట్ చెక్‌లిస్ట్ మరియు దరఖాస్తు విధానాల గురించి మాత్రమే సహాయం చేయగలను.",
        "unsupported": "\"{query}\" కు సంబంధించిన అడ్మిన్ ఆమోదించిన ప్రభుత్వ పథకం సమాచారం మా డేటాబేస్‌లో లేదు. తప్పుడు సమాచారం ఇవ్వకుండా ఉండేందుకు నేను అంచనా సమాచారం ఇవ్వను. మీరు మానవ సహాయం (Human Assistance) కోరవచ్చు.",
        "ambiguous_elig": "మీ అర్హతను పరిశీలించడానికి దయచేసి పథకం పేరు, మీ రాష్ట్రం మరియు ప్రాథమిక వివరాలు తెలియజేయండి. గమనిక: ఇది కేవలం సమాచార మార్గదర్శనం మాత్రమే, అధికారిక ప్రభుత్వ నిర్ణయం కాదు.",
        "ready_summary": "మీరు ఇచ్చిన వివరాల ప్రకారం, **{scheme}** పథకం మీకు **{status}** గా కనిపిస్తోంది (ఇది సమాచార మార్గదర్శనం మాత్రమే, అధికారిక నిర్ణయం కాదు).\n\n**అవసరమైన ముఖ్య పత్రాలు:** {docs}.",
        "lang_switched": "భాష **తెలుగు (Telugu)** కు మార్చబడింది. మీ మునుపటి సంభాషణ ఆధారంగా కొనసాగిద్దాం.",
    },
    "hi": {
        "greeting_match": "मैं आपको **{scheme}** के बारे में जानकारी देने में मदद कर सकता हूँ।",
        "ask_state": "आप किस राज्य (State) में पढ़ाई या निवास कर रहे हैं?",
        "ask_income": "आपके परिवार की अनुमानित वार्षिक आय कितनी है? (जैसे: 1 लाख से कम, 2.5 लाख से कम)",
        "ask_occupation": "आपका वर्तमान व्यवसाय क्या है? (छात्र, किसान, नौकरी की तलाश, वरिष्ठ नागरिक)",
        "ask_age": "आपकी आयु वर्ग क्या है? (जैसे: 18-25, 26-40, 60+)",
        "ask_land": "क्या आपके परिवार के नाम पर कृषि भूमि (Land Record) है? (हाँ / नहीं)",
        "ask_education": "आपकी वर्तमान शिक्षा स्तर क्या है? (जैसे: B.Tech, डिप्लोमा, स्नातक)",
        "ask_student": "क्या आप वर्तमान में किसी मान्यता प्राप्त कॉलेज या स्कूल में पढ़ रहे हैं? (हाँ / नहीं)",
        "noise_prompt": "आवाज़ में पृष्ठभूमि शोर (background noise) या कम स्पष्टता पाई गई (\"{text}\")। कृपया ऊपर टेक्स्ट को सुधारें या स्पष्ट रूप से फिर से बोलें।",
        "unrelated": "मैं **AI for Citizen** हूँ और केवल सरकारी योजनाओं, पात्रता मार्गदर्शन, दस्तावेज़ सूची और आवेदन प्रक्रिया में मदद करता हूँ। कृपया योजनाओं से जुड़ा प्रश्न पूछें।",
        "unsupported": "हमारे सत्यापित डेटाबेस में \"{query}\" से संबंधित कोई स्वीकृत सरकारी योजना नहीं मिली। सटीकता के लिए मैं बिना प्रमाणित स्रोत के जानकारी नहीं बनाता।",
        "ambiguous_elig": "सही पात्रता मार्गदर्शन के लिए कृपया योजना, अपना राज्य और आय/शिक्षा विवरण बताएं। यह केवल सूचनात्मक मार्गदर्शन है, आधिकारिक सरकारी निर्णय नहीं।",
        "ready_summary": "आपकी जानकारी के अनुसार, **{scheme}** एक **{status}** है (केवल सूचनात्मक मार्गदर्शन, आधिकारिक निर्णय नहीं)।\n\n**आवश्यक दस्तावेज़:** {docs}।",
        "lang_switched": "भाषा **हिन्दी (Hindi)** में बदल दी गई है। आइए आपकी सेवा यात्रा को आगे बढ़ाएं।",
    },
    "ta": {
        "greeting_match": "**{scheme}** திட்டம் பற்றிய தகவல்களை ஆராய நான் உங்களுக்கு உதவ முடியும்.",
        "ask_state": "நீங்கள் எந்த மாநிலத்தில் (State) படிக்கிறீர்கள் அல்லது வசிக்கிறீர்கள்?",
        "ask_income": "உங்கள் குடும்பத்தின் ஆண்டு வருமானம் எவ்வளவு? (எ.கா: 1 லட்சத்திற்கு கீழ், 2.5 லட்சத்திற்கு கீழ்)",
        "ask_occupation": "உங்கள் தற்போதைய தொழில் என்ன? (மாணவர், விவசாயி, வேலை தேடுபவர், மூத்த குடிமகன்)",
        "ask_age": "உங்கள் வயது பிரிவு என்ன? (எ.கா: 18-25, 26-40, 60+)",
        "ask_land": "உங்கள் குடும்பத்திற்கு விவசாய நிலம் உள்ளதா? (ஆம் / இல்லை)",
        "ask_education": "உங்கள் தற்போதைய கல்வித் தகுதி என்ன?",
        "ask_student": "நீங்கள் தற்போது அங்கீகரிக்கப்பட்ட கல்லூரி அல்லது பள்ளியில் படிக்கிறீர்களா? (ஆம் / இல்லை)",
        "noise_prompt": "குரல் பதிவில் பின்னணி இரைச்சல் (background noise) உள்ளது (\"{text}\"). தயவுசெய்து உரையைச் சரிசெய்து மீண்டும் அனுப்பவும்.",
        "unrelated": "நான் **AI for Citizen** உதவியாளர். இந்திய அரசு நலத்திட்டங்கள், தகுதி வழிகாட்டுதல் மற்றும் ஆவணங்கள் குறித்து மட்டுமே உதவ முடியும்.",
        "unsupported": "\"{query}\" தொடர்பான அங்கீகரிக்கப்பட்ட அரசுத் திட்டம் எங்கள் தரவுத்தளத்தில் இல்லை. தவறான தகவலை நான் உருவாக்க மாட்டேன்.",
        "ambiguous_elig": "தகுதி வழிகாட்டுதலுக்கு உங்கள் மாநிலம் மற்றும் அடிப்படை விவரங்களைப் பகிரவும். இது தகவல் வழிகாட்டுதல் மட்டுமே, அதிகாரப்பூர்வ முடிவு அல்ல.",
        "ready_summary": "நீங்கள் பகிர்ந்த தகவலின் அடிப்படையில், **{scheme}** உங்களுக்கு **{status}** ஆகத் தெரிகிறது (தகவல் வழிகாட்டுதல் மட்டுமே).\n\n**தேவையான ஆவணங்கள்:** {docs}.",
        "lang_switched": "மொழி **தமிழ் (Tamil)** ஆக மாற்றப்பட்டது.",
    },
    "kn": {
        "greeting_match": "**{scheme}** ಯೋಜನೆಯ ಬಗ್ಗೆ ತಿಳಿದುಕೊಳ್ಳಲು ನಾನು ನಿಮಗೆ ಸಹಾಯ ಮಾಡಬಲ್ಲೆ.",
        "ask_state": "ನೀವು ಯಾವ ರಾಜ್ಯದಲ್ಲಿ (State) ಓದುತ್ತಿದ್ದೀರಿ ಅಥವಾ ವಾಸಿಸುತ್ತಿದ್ದೀರಿ?",
        "ask_income": "ನಿಮ್ಮ ಕುಟುಂಬದ ವಾರ್ಷಿಕ ಆದಾಯ ಎಷ್ಟು?",
        "ask_occupation": "ನಿಮ್ಮ ಪ್ರಸ್ತುತ ವೃತ್ತಿ ಏನು? (ವಿದ್ಯಾರ್ಥಿ, ರೈತ, ಉದ್ಯೋಗಾಕಾಂಕ್ಷಿ, ಹಿರಿಯ ನಾಗರಿಕ)",
        "ask_age": "ನಿಮ್ಮ ವಯಸ್ಸಿನ ಗುಂಪು ಯಾವುದು? (ಉದಾ: 18-25, 60+)",
        "ask_land": "ನಿಮ್ಮ ಕುಟುಂಬವು ಕೃಷಿ ಭೂಮಿಯನ್ನು ಹೊಂದಿದೆಯೇ? (ಹೌದು / ಇಲ್ಲ)",
        "ask_education": "ನಿಮ್ಮ ಪ್ರಸ್ತುತ ಶಿಕ್ಷಣ ಮಟ್ಟ ಏನು?",
        "ask_student": "ನೀವು ಪ್ರಸ್ತುತ ಕಾಲೇಜು ಅಥವಾ ಶಾಲೆಯಲ್ಲಿ ಓದುತ್ತಿದ್ದೀರಾ?",
        "noise_prompt": "ಧ್ವನಿಯಲ್ಲಿ ಹಿನ್ನೆಲೆ ಶಬ್ದ (background noise) ಕಂಡುಬಂದಿದೆ (\"{text}\"). ದಯವಿಟ್ಟು ಪಠ್ಯವನ್ನು ಸರಿಪಡಿಸಿ ಮತ್ತೆ ಕಳುಹಿಸಿ.",
        "unrelated": "ನಾನು **AI for Citizen** ಸಹಾಯಕ. ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು, ಅರ್ಹತೆ ಮತ್ತು ದಾಖಲೆಗಳ ಬಗ್ಗೆ ಮಾತ್ರ ಸಹಾಯ ಮಾಡಬಲ್ಲೆ.",
        "unsupported": "\"{query}\" ಗೆ ಸಂಬಂಧಿಸಿದ ಅನುಮೋದಿತ ಸರ್ಕಾರಿ ಯೋಜನೆ ನಮ್ಮ ಡೇಟಾಬೇಸ್‌ನಲ್ಲಿ ಕಂಡುಬಂದಿಲ್ಲ.",
        "ambiguous_elig": "ಅರ್ಹತೆ ಮಾರ್ಗದರ್ಶನಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ನಿಮ್ಮ ರಾಜ್ಯ ಮತ್ತು ಮೂಲ ವಿವರಗಳನ್ನು ನೀಡಿ. ಇದು ಮಾಹಿತಿ ಮಾರ್ಗದರ್ಶನ ಮಾತ್ರ.",
        "ready_summary": "ನಿಮ್ಮ ವಿವರಗಳ ಆಧಾರದ ಮೇಲೆ **{scheme}** **{status}** ಆಗಿದೆ.\n\n**ಅಗತ್ಯ ದಾಖಲೆಗಳು:** {docs}.",
        "lang_switched": "ಭಾಷೆಯನ್ನು **ಕನ್ನಡ (Kannada)** ಕ್ಕೆ ಬದಲಾಯಿಸಲಾಗಿದೆ.",
    },
    "ml": {
        "greeting_match": "**{scheme}** പദ്ധതിയെക്കുറിച്ച് അറിയാൻ ഞാൻ നിങ്ങളെ സഹായിക്കാം.",
        "ask_state": "നിങ്ങൾ ഏത് സംസ്ഥാനത്താണ് (State) പഠിക്കുന്നത് അല്ലെങ്കിൽ താമസിക്കുന്നത്?",
        "ask_income": "നിങ്ങളുടെ കുടുംബത്തിന്റെ വാർഷിക വരുമാനം എത്രയാണ്?",
        "ask_occupation": "നിങ്ങളുടെ നിലവിലെ തൊഴിൽ എന്താണ്?",
        "ask_age": "നിങ്ങളുടെ പ്രായപരിധി ഏതാണ്?",
        "ask_land": "നിങ്ങളുടെ കുടുംബത്തിന് കൃഷിഭൂമി ഉണ്ടോ?",
        "ask_education": "നിങ്ങളുടെ നിലവിലെ വിദ്യാഭ്യാസ യോഗ്യത എന്താണ്?",
        "ask_student": "നിങ്ങൾ നിലവിൽ അംഗീകൃത കോളേജിൽ പഠിക്കുകയാണോ?",
        "noise_prompt": "ശബ്ദത്തിൽ പശ്ചാത്തല ശബ്ദം (background noise) കൂടുതലാണ് (\"{text}\"). ദയവായി വാചകം തിരുത്തി വീണ്ടും അയയ്ക്കുക.",
        "unrelated": "ഞാൻ **AI for Citizen** ആണ്. സർക്കാർ പദ്ധതികൾ, രേഖകൾ, അപേക്ഷാ മാർഗ്ഗനിർദ്ദേശങ്ങൾ എന്നിവയിൽ മാത്രമാണ് സഹായിക്കാനാവുക.",
        "unsupported": "\"{query}\" എന്നതുമായി ബന്ധപ്പെട്ട അംഗീകൃത സർക്കാർ പദ്ധതി കണ്ടെത്താനായില്ല.",
        "ambiguous_elig": "യോഗ്യതാ മാർഗ്ഗനിർദ്ദേശത്തിനായി ദയവായി നിങ്ങളുടെ സംസ്ഥാനവും അടിസ്ഥാന വിവരങ്ങളും നൽകുക. ഇത് വിവരദായക മാർഗ്ഗനിർദ്ദേശം മാത്രമാണ്.",
        "ready_summary": "നിങ്ങളുടെ വിവരങ്ങൾ പ്രകാരം **{scheme}** ഒരു **{status}** ആണ്.\n\n**ആവശ്യമായ രേഖകൾ:** {docs}.",
        "lang_switched": "ഭാഷ **മലയാളം (Malayalam)** ലേക്ക് മാറ്റിയിരിക്കുന്നു.",
    },
    "mr": {
        "greeting_match": "मी तुम्हाला **{scheme}** योजनेबद्दल माहिती मिळवण्यास मदत करू शकतो.",
        "ask_state": "तुम्ही कोणत्या राज्यात (State) शिक्षण घेत आहात किंवा राहता?",
        "ask_income": "तुमच्या कुटुंबाचे वार्षिक उत्पन्न किती आहे?",
        "ask_occupation": "तुमचा सध्याचा व्यवसाय काय आहे? (विद्यार्थी, शेतकरी, नोकरी शोधणारे, ज्येष्ठ नागरिक)",
        "ask_age": "तुमचा वयोगट कोणता आहे?",
        "ask_land": "तुमच्या कुटुंबाकडे शेतजमीन आहे का?",
        "ask_education": "तुमची सध्याची शैक्षणिक पातळी काय आहे?",
        "ask_student": "तुम्ही सध्या मान्यताप्राप्त महाविद्यालयात शिकत आहात का?",
        "noise_prompt": "आवाजात पार्श्वभूमीचा गोंगाट (background noise) आढळला (\"{text}\"). कृपया मजकूर दुरुस्त करून पुन्हा पाठवा.",
        "unrelated": "मी **AI for Citizen** आहे आणि फक्त शासकीय योजना, पात्रता मार्गदर्शन आणि कागदपत्रांबाबत मदत करतो.",
        "unsupported": "\"{query}\" शी संबंधित मंजूर शासकीय योजना आमच्या डेटाबेसमध्ये आढळली नाही.",
        "ambiguous_elig": "पात्रता मार्गदर्शनासाठी कृपया तुमचे राज्य आणि आवश्यक तपशील सांगा. हे केवळ माहितीपूर्ण मार्गदर्शन आहे, अधिकृत निर्णय नाही.",
        "ready_summary": "तुमच्या माहितीनुसार **{scheme}** ही योजना **{status}** दिसते.\n\n**आवश्यक कागदपत्रे:** {docs}.",
        "lang_switched": "भाषा **मराठी (Marathi)** मध्ये बदलली आहे.",
    },
    "bn": {
        "greeting_match": "আমি আপনাকে **{scheme}** সম্পর্কে জানতে সাহায্য করতে পারি।",
        "ask_state": "আপনি কোন রাজ্যে (State) পড়াশোনা বা বসবাস করছেন?",
        "ask_income": "আপনার পরিবারের বার্ষিক আয় কত?",
        "ask_occupation": "আপনার বর্তমান পেশা কী? (ছাত্র, কৃষক, চাকরিপ্রার্থী, প্রবীণ নাগরিক)",
        "ask_age": "আপনার বয়সসীমা কত?",
        "ask_land": "আপনার পরিবারের কি চাষযোগ্য কৃষি জমি আছে?",
        "ask_education": "আপনার বর্তমান শিক্ষাগত যোগ্যতা কী?",
        "ask_student": "আপনি কি বর্তমানে কোনো স্বীকৃত কলেজ বা স্কুলে পড়ছেন?",
        "noise_prompt": "ভয়েস ইনপুটে ব্যাকগ্রাউন্ড নয়েজ বা অস্পষ্টতা পাওয়া গেছে (\"{text}\")। অনুগ্রহ করে লেখাটি সংশোধন করে আবার পাঠান।",
        "unrelated": "আমি **AI for Citizen** সহকারী। আমি শুধুমাত্র সরকারি প্রকল্প, যোগ্যতার নির্দেশিকা ও নথিপত্রের বিষয়ে সাহায্য করতে পারি।",
        "unsupported": "\"{query}\" সম্পর্কিত কোনো অনুমোদিত সরকারি প্রকল্প আমাদের ডেটাবেসে পাওয়া যায়নি।",
        "ambiguous_elig": "যোগ্যতা যাচাইয়ের নির্দেশনার জন্য অনুগ্রহ করে আপনার রাজ্য ও প্রয়োজনীয় তথ্য দিন। এটি কেবল তথ্যগত সহায়তা, সরকারি সিদ্ধান্ত নয়।",
        "ready_summary": "আপনার তথ্যের ভিত্তিতে **{scheme}** একটি **{status}**।\n\n**প্রয়োজনীয় নথিপত্র:** {docs}।",
        "lang_switched": "ভাষা **বাংলা (Bengali)**-তে পরিবর্তন করা হয়েছে।",
    },
}


INDIAN_STATES = [
    "telangana", "andhra pradesh", "tamil nadu", "karnataka", "maharashtra",
    "kerala", "west bengal", "uttar pradesh", "delhi", "gujarat", "rajasthan",
    "odisha", "bihar", "madhya pradesh", "punjab", "haryana", "assam",
]

UNRELATED_KEYWORDS = [
    "cricket", "ipl", "world cup", "movie", "song", "recipe", "biryani", "weather",
    "bitcoin", "stock price", "joke", "poem", "horoscope", "football", "python code",
]

NOISE_MARKERS = ["[noise]", "[inaudible]", "???", "uhhh", "static noise"]


def _phrase(lang: str, key: str, **kwargs) -> str:
    lang_dict = LOCALIZED_PHRASES.get(lang, LOCALIZED_PHRASES["en"])
    tmpl = lang_dict.get(key) or LOCALIZED_PHRASES["en"][key]
    return tmpl.format(**kwargs) if kwargs else tmpl


def extract_entities_from_text(text: str, current_context: dict[str, Any]) -> dict[str, Any]:
    """Extracts citizen profile attributes from multilingual & code-mixed natural language."""
    lowered = text.lower().strip()
    updated = dict(current_context)

    # State extraction
    for st in INDIAN_STATES:
        if st in lowered:
            updated["state"] = st.title()
            break
    if "ap" in re.findall(r"\bap\b", lowered):
        updated["state"] = "Andhra Pradesh"
    elif "ts" in re.findall(r"\bts\b", lowered):
        updated["state"] = "Telangana"

    # Education & Student status (handles code-mixed: "B.Tech second year chaduvutunna")
    if any(k in lowered for k in ["b.tech", "btech", "b.e", "engineering", "polytechnic", "diploma", "degree", "chaduvutunna", "studying", "college", "student", "vidyarthi"]):
        updated["student_status"] = "enrolled"
        updated["occupation"] = updated.get("occupation") or "student"
    if any(k in lowered for k in ["b.tech", "btech", "engineering"]):
        updated["education_level"] = "btech"
    elif "diploma" in lowered or "polytechnic" in lowered:
        updated["education_level"] = "diploma"
    elif any(k in lowered for k in ["postgraduate", "m.tech", "mba", "mca", "pg"]):
        updated["education_level"] = "postgraduate"
    elif any(k in lowered for k in ["undergraduate", "degree", "b.sc", "b.com", "ba "]):
        updated["education_level"] = "undergraduate"
    elif "intermediate" in lowered or "12th" in lowered or "11th" in lowered:
        updated["education_level"] = "intermediate"

    # Occupation
    if any(k in lowered for k in ["farmer", "kisan", "rythu", "raitu", "vivasayi", "farming", "crop", "రైతు", "किसान"]):
        updated["occupation"] = "farmer"
    elif any(k in lowered for k in ["unemployed", "job seeker", "looking for job", "udyogam", "rojgar", "naukri"]):
        updated["occupation"] = "unemployed"

    # Land holding
    if any(k in lowered for k in ["have land", "own land", "cultivable land", "pattadar", "2 acres", "acres", "bhoomi undi", "zameen hai"]):
        updated["land_holding"] = "yes"
    elif any(k in lowered for k in ["no land", "landless", "bhoomi ledu"]):
        updated["land_holding"] = "no"

    # Age group
    age_match = re.search(r"\b(\d{2})\s*(years|yrs|year|age|వయస్సు|साल)\b", lowered)
    if age_match:
        age = int(age_match.group(1))
        if age < 18:
            updated["age_group"] = "under_18"
        elif age <= 25:
            updated["age_group"] = "18-25"
        elif age <= 40:
            updated["age_group"] = "26-40"
        elif age <= 59:
            updated["age_group"] = "41-59"
        else:
            updated["age_group"] = "60_plus"
    elif any(k in lowered for k in ["senior citizen", "old age", "60+", "above 60", "elderly", "retired", "వృద్ధాప్య"]):
        updated["age_group"] = "60_plus"

    # Income category
    if any(k in lowered for k in ["bpl", "white ration", "antyodaya"]):
        updated["income_category"] = "bpl"
    elif any(k in lowered for k in ["below 1", "under 1 lakh", "1 lakh below", "80,000", "90,000", "50,000"]):
        updated["income_category"] = "below_1l"
    elif any(k in lowered for k in ["below 2.5", "under 2.5", "2 lakh", "1.5 lakh", "1.8 lakh", "2.5 lakh", "2.5l"]):
        updated["income_category"] = "below_2.5l"
    elif any(k in lowered for k in ["3 lakh", "4 lakh", "2.5 to 5", "5 lakh"]):
        updated["income_category"] = "2.5l_to_5l"
    elif any(k in lowered for k in ["6 lakh", "7 lakh", "8 lakh"]):
        updated["income_category"] = "5l_to_8l"
    elif any(k in lowered for k in ["10 lakh", "12 lakh", "above 8"]):
        updated["income_category"] = "above_8l"

    # Direct short answers to the last asked question
    last_asked = current_context.get("last_asked_field")
    if last_asked and not updated.get(last_asked):
        if last_asked == "state" and len(lowered.split()) <= 4 and not any(w in lowered for w in ["scholarship", "scheme", "help", "english", "telugu", "hindi"]):
            updated["state"] = text.strip().title()
        elif last_asked == "land_holding":
            if any(w in lowered for w in ["yes", "avunu", "haan", "aam", "houdu", "have"]):
                updated["land_holding"] = "yes"
            elif any(w in lowered for w in ["no", "kadu", "ledu", "nahi", "illai", "illa"]):
                updated["land_holding"] = "no"
        elif last_asked == "student_status":
            if any(w in lowered for w in ["yes", "avunu", "haan", "aam", "studying", "enrolled"]):
                updated["student_status"] = "enrolled"
            elif any(w in lowered for w in ["no", "not", "kadu", "nahi"]):
                updated["student_status"] = "not_enrolled"

    return updated


def detect_language_switch(text: str) -> Optional[str]:
    lowered = text.lower()
    mapping = {
        "en": ["switch to english", "speak in english", "english please", "in english"],
        "te": ["switch to telugu", "telugu lo", "in telugu", "speak telugu"],
        "hi": ["switch to hindi", "hindi mein", "in hindi", "speak hindi"],
        "ta": ["switch to tamil", "tamil la", "in tamil", "speak tamil"],
        "kn": ["switch to kannada", "kannada dalli", "in kannada", "speak kannada"],
        "ml": ["switch to malayalam", "in malayalam", "speak malayalam"],
        "mr": ["switch to marathi", "marathi madhe", "in marathi", "speak marathi"],
        "bn": ["switch to bengali", "bangla te", "in bengali", "speak bengali"],
    }
    for code, triggers in mapping.items():
        if any(t in lowered for t in triggers):
            return code
    return None


def _pick_next_question(lang: str, scheme: GovernmentScheme, profile: dict[str, Any], asked_fields: list[str]) -> tuple[Optional[str], Optional[str]]:
    questions = get_scheme_questions(scheme)
    field_key_to_phrase = {
        "state": "ask_state",
        "income_category": "ask_income",
        "occupation": "ask_occupation",
        "age_group": "ask_age",
        "land_holding": "ask_land",
        "education_level": "ask_education",
        "student_status": "ask_student",
    }
    for q in questions:
        fname = q["field_name"]
        if not q["is_required"]:
            continue
        # Never repeat already answered or already asked questions
        if profile.get(fname):
            continue
        if fname in asked_fields:
            continue
        phrase_key = field_key_to_phrase.get(fname)
        prompt = _phrase(lang, phrase_key) if phrase_key else q["prompt"]
        return fname, prompt
    return None, None


async def _try_external_llm(
    message: str,
    lang: str,
    rag_chunks: list[dict[str, Any]],
    profile: dict[str, Any],
    next_question: Optional[str],
) -> Optional[str]:
    if not settings.LLM_API_KEY or settings.LLM_PROVIDER == "local":
        return None
    context_lines = []
    for c in rag_chunks:
        context_lines.append(
            f"- {c['title']} ({c['scheme_code']}): Benefits={c['benefits']} | State={c['state']} | Source={c['source_title']} | URL={c['official_url']}"
        )
    system_prompt = (
        "You are AI for Citizen, a multilingual Indian government service assistant. "
        f"Respond strictly in {LANGUAGE_NAMES.get(lang, 'English')}. "
        "ONLY use facts from the Approved Knowledge Base below. NEVER invent schemes, amounts, or deadlines. "
        "NEVER claim to make an official eligibility decision. "
        f"User profile collected so far: {json.dumps(profile)}. "
        f"Approved Knowledge Base:\n" + "\n".join(context_lines)
    )
    if next_question:
        system_prompt += f"\nAsk this helpful follow-up question concisely: {next_question}"

    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            if settings.LLM_PROVIDER == "gemini":
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.LLM_MODEL}:generateContent?key={settings.LLM_API_KEY}"
                resp = await client.post(url, json={
                    "contents": [{"role": "user", "parts": [{"text": f"{system_prompt}\n\nCitizen: {message}"}]}]
                })
                if resp.status_code == 200:
                    data = resp.json()
                    return data["candidates"][0]["content"]["parts"][0]["text"]
            elif settings.LLM_PROVIDER == "openai":
                resp = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.LLM_API_KEY}"},
                    json={
                        "model": settings.LLM_MODEL or "gpt-4o-mini",
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": message},
                        ],
                    },
                )
                if resp.status_code == 200:
                    return resp.json()["choices"][0]["message"]["content"]
    except Exception:
        return None
    return None


async def process_chat_turn(
    db: Session,
    *,
    conversation: ChatConversation,
    user_message: str,
    requested_language: Optional[str] = None,
    transcript_confidence: Optional[float] = None,
    was_corrected: bool = False,
) -> dict[str, Any]:
    lang = requested_language or conversation.current_language or "en"
    switched_lang = detect_language_switch(user_message)
    lang_just_switched = False
    if switched_lang:
        lang = switched_lang
        lang_just_switched = True
    elif requested_language and requested_language != conversation.current_language:
        lang_just_switched = True

    conversation.current_language = lang

    try:
        ctx = json.loads(conversation.context_json) if conversation.context_json else {}
    except Exception:
        ctx = {}

    profile: dict[str, Any] = ctx.get("profile", {})
    asked_fields: list[str] = ctx.get("asked_fields", [])

    # Save user message
    user_msg_row = ConversationMessage(
        conversation_id=conversation.id,
        sender="user",
        language=lang,
        original_text=user_message,
        transcript_confidence=transcript_confidence,
        was_corrected=was_corrected,
    )
    db.add(user_msg_row)
    db.flush()

    lowered = user_message.lower().strip()

    # 1. Background noise / low STT confidence handling
    has_noise = (transcript_confidence is not None and transcript_confidence < 0.65) or any(m in lowered for m in NOISE_MARKERS)
    if has_noise and not was_corrected:
        reply_text = _phrase(lang, "noise_prompt", text=user_message)
        bot_msg = ConversationMessage(
            conversation_id=conversation.id,
            sender="assistant",
            language=lang,
            original_text=reply_text,
            intent="noise_clarification",
            sources_json="[]",
        )
        db.add(bot_msg)
        db.commit()
        return {
            "conversation_id": conversation.id,
            "user_message_id": user_msg_row.id,
            "assistant_message_id": bot_msg.id,
            "language": lang,
            "reply": reply_text,
            "intent": "noise_clarification",
            "needs_transcript_review": True,
            "sources": [],
            "active_scheme": None,
            "collected_profile": profile,
            "eligibility_preview": None,
            "needs_human_assistance": False,
        }

    # 2. Extract profile entities without losing prior context
    profile = extract_entities_from_text(user_message, {**profile, "last_asked_field": ctx.get("last_asked_field")})
    profile.pop("last_asked_field", None)

    # 3. Handle pure language switch command
    if lang_just_switched and len(lowered.split()) <= 6 and any(k in lowered for k in ["english", "telugu", "hindi", "tamil", "kannada", "malayalam", "marathi", "bengali"]):
        active_scheme = None
        if conversation.active_scheme_id:
            active_scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == conversation.active_scheme_id).first()
        reply_parts = [_phrase(lang, "lang_switched")]
        next_field = None
        if active_scheme:
            next_field, q_text = _pick_next_question(lang, active_scheme, profile, asked_fields)
            if q_text:
                reply_parts.append(q_text)
                if next_field:
                    asked_fields.append(next_field)
                    ctx["last_asked_field"] = next_field
        reply_text = "\n\n".join(reply_parts)
        ctx["profile"] = profile
        ctx["asked_fields"] = asked_fields
        conversation.context_json = json.dumps(ctx)
        bot_msg = ConversationMessage(
            conversation_id=conversation.id,
            sender="assistant",
            language=lang,
            original_text=reply_text,
            intent="language_switch",
            sources_json="[]",
            follow_up_field=next_field,
        )
        db.add(bot_msg)
        db.commit()
        return {
            "conversation_id": conversation.id,
            "user_message_id": user_msg_row.id,
            "assistant_message_id": bot_msg.id,
            "language": lang,
            "reply": reply_text,
            "intent": "language_switch",
            "needs_transcript_review": False,
            "sources": [],
            "active_scheme": {"id": active_scheme.id, "title": active_scheme.title, "slug": active_scheme.slug} if active_scheme else None,
            "collected_profile": profile,
            "eligibility_preview": evaluate_eligibility(active_scheme, profile) if active_scheme else None,
            "needs_human_assistance": False,
        }

    # 4. Out-of-scope / unrelated query detection
    if any(kw in lowered for kw in UNRELATED_KEYWORDS):
        reply_text = _phrase(lang, "unrelated")
        ctx["profile"] = profile
        conversation.context_json = json.dumps(ctx)
        bot_msg = ConversationMessage(
            conversation_id=conversation.id,
            sender="assistant",
            language=lang,
            original_text=reply_text,
            intent="out_of_scope",
            sources_json="[]",
        )
        db.add(bot_msg)
        db.commit()
        return {
            "conversation_id": conversation.id,
            "user_message_id": user_msg_row.id,
            "assistant_message_id": bot_msg.id,
            "language": lang,
            "reply": reply_text,
            "intent": "out_of_scope",
            "needs_transcript_review": False,
            "sources": [],
            "active_scheme": None,
            "collected_profile": profile,
            "eligibility_preview": None,
            "needs_human_assistance": False,
        }

    # 5. Check if user asked an ambiguous eligibility question with no scheme context
    has_domain_topic = any(
        kw in lowered
        for kw in [
            "scholarship", "btech", "student", "farmer", "kisan", "rythu", "pension",
            "senior", "health", "ayushman", "house", "housing", "awas", "job", "employment",
            "women", "pragati", "pmfby", "ncs", "pmjay", "pmay",
        ]
    )
    if any(w in lowered for w in ["am i eligible", "check eligibility", "am i qualified", "eligibility?"]) and not conversation.active_scheme_id and not has_domain_topic:
        reply_text = _phrase(lang, "ambiguous_elig")
        bot_msg = ConversationMessage(
            conversation_id=conversation.id,
            sender="assistant",
            language=lang,
            original_text=reply_text,
            intent="ambiguous_eligibility",
            sources_json="[]",
        )
        db.add(bot_msg)
        db.commit()
        return {
            "conversation_id": conversation.id,
            "user_message_id": user_msg_row.id,
            "assistant_message_id": bot_msg.id,
            "language": lang,
            "reply": reply_text,
            "intent": "ambiguous_eligibility",
            "needs_transcript_review": False,
            "sources": [],
            "active_scheme": None,
            "collected_profile": profile,
            "eligibility_preview": None,
            "needs_human_assistance": True,
        }

    # 6. Retrieve ONLY admin-approved schemes/sources
    rag_chunks = retrieve_rag_context(db, query=user_message, active_scheme_id=conversation.active_scheme_id, top_k=3)

    # 6. Unsupported / unapproved scheme check
    if not rag_chunks:
        reply_text = _phrase(lang, "unsupported", query=user_message)
        ctx["profile"] = profile
        conversation.context_json = json.dumps(ctx)
        bot_msg = ConversationMessage(
            conversation_id=conversation.id,
            sender="assistant",
            language=lang,
            original_text=reply_text,
            intent="unsupported_scheme",
            sources_json="[]",
        )
        db.add(bot_msg)
        db.commit()
        return {
            "conversation_id": conversation.id,
            "user_message_id": user_msg_row.id,
            "assistant_message_id": bot_msg.id,
            "language": lang,
            "reply": reply_text,
            "intent": "unsupported_scheme",
            "needs_transcript_review": False,
            "sources": [],
            "active_scheme": None,
            "collected_profile": profile,
            "eligibility_preview": None,
            "needs_human_assistance": True,
        }

    # 7. Grounded Consultation & Follow-up Journey
    top_chunk = rag_chunks[0]
    active_scheme: GovernmentScheme = top_chunk["scheme"]
    conversation.active_scheme_id = active_scheme.id
    if conversation.title == "Citizen Service Consultation":
        conversation.title = f"{active_scheme.title[:60]}"

    elig_preview = evaluate_eligibility(active_scheme, profile)
    next_field, next_question = _pick_next_question(lang, active_scheme, profile, asked_fields)

    sources_payload = [
        {
            "scheme_id": c["scheme_id"],
            "title": c["title"],
            "source_title": c["source_title"],
            "official_url": c["official_url"],
            "last_verified_date": c["last_verified_date"],
            "is_sample_demo": c["is_sample_demo"],
        }
        for c in rag_chunks
    ]

    llm_reply = await _try_external_llm(user_message, lang, rag_chunks, profile, next_question)
    if llm_reply:
        reply_text = llm_reply
    else:
        parts = []
        if lang_just_switched:
            parts.append(_phrase(lang, "lang_switched"))
        parts.append(_phrase(lang, "greeting_match", scheme=active_scheme.title))
        parts.append(f"**Benefits:** {active_scheme.benefits}")

        if next_question:
            parts.append(next_question)
            if next_field:
                asked_fields.append(next_field)
                ctx["last_asked_field"] = next_field
        else:
            doc_names = ", ".join(d.document_name for d in active_scheme.required_documents[:5])
            parts.append(_phrase(
                lang,
                "ready_summary",
                scheme=active_scheme.title,
                status=elig_preview["status_label"],
                docs=doc_names or "Aadhaar Card, Supporting Certificates",
            ))
            parts.append(f"_{DISCLAIMER_TEXT}_")
            ctx.pop("last_asked_field", None)

        reply_text = "\n\n".join(parts)

    ctx["profile"] = profile
    ctx["asked_fields"] = asked_fields
    conversation.context_json = json.dumps(ctx, ensure_ascii=False)

    intent = "eligibility_followup" if next_question else "service_readiness_guidance"
    bot_msg = ConversationMessage(
        conversation_id=conversation.id,
        sender="assistant",
        language=lang,
        original_text=reply_text,
        intent=intent,
        sources_json=json.dumps(sources_payload, ensure_ascii=False),
        follow_up_field=next_field,
    )
    db.add(bot_msg)

    # Persist/update ServiceCase & personalized Document Checklist when journey completes (or has progress)
    case_id = None
    case_ref = None
    checklist_items = []
    if not next_question or len(profile) >= 2:
        existing_case = (
            db.query(ServiceCase)
            .filter(ServiceCase.conversation_id == conversation.id, ServiceCase.scheme_id == active_scheme.id)
            .first()
        )
        if existing_case:
            existing_case.collected_profile_json = json.dumps(profile, ensure_ascii=False)
            existing_case.eligibility_status = elig_preview["status"]
            existing_case.matched_criteria_json = json.dumps(elig_preview["matched_criteria"], ensure_ascii=False)
            existing_case.unverified_criteria_json = json.dumps(
                elig_preview["unverified_criteria"] + elig_preview["mismatched_criteria"], ensure_ascii=False
            )
            existing_case.missing_fields_json = json.dumps(elig_preview["missing_fields"], ensure_ascii=False)
            existing_case.recommended_action = elig_preview["recommended_action"]
            case_obj = existing_case
        else:
            case_obj = ServiceCase(
                user_id=conversation.user_id,
                session_token=conversation.session_token,
                scheme_id=active_scheme.id,
                conversation_id=conversation.id,
                collected_profile_json=json.dumps(profile, ensure_ascii=False),
                eligibility_status=elig_preview["status"],
                matched_criteria_json=json.dumps(elig_preview["matched_criteria"], ensure_ascii=False),
                unverified_criteria_json=json.dumps(
                    elig_preview["unverified_criteria"] + elig_preview["mismatched_criteria"], ensure_ascii=False
                ),
                missing_fields_json=json.dumps(elig_preview["missing_fields"], ensure_ascii=False),
                recommended_action=elig_preview["recommended_action"],
            )
            db.add(case_obj)
            db.flush()
            case_obj.case_reference = f"JM-CASE-{case_obj.id:04d}"
        case_id = case_obj.id
        case_ref = case_obj.case_reference or f"JM-CASE-{case_obj.id:04d}"
        db.commit()
        checklist_items = generate_or_sync_checklist(
            db,
            scheme=active_scheme,
            session_token=conversation.session_token,
            user_id=conversation.user_id,
            case_id=case_id,
        )
    else:
        db.commit()

    return {
        "conversation_id": conversation.id,
        "user_message_id": user_msg_row.id,
        "assistant_message_id": bot_msg.id,
        "language": lang,
        "reply": reply_text,
        "intent": intent,
        "needs_transcript_review": False,
        "sources": sources_payload,
        "active_scheme": {
            "id": active_scheme.id,
            "title": active_scheme.title,
            "slug": active_scheme.slug,
            "official_url": active_scheme.official_url,
        },
        "collected_profile": profile,
        "eligibility_preview": elig_preview,
        "case_id": case_id,
        "case_reference": case_ref if case_id else None,
        "case_file_pdf_url": f"/api/cases/{case_id}/pdf" if case_id else None,
        "checklist_url": f"/checklist?scheme_id={active_scheme.id}",
        "application_guidance_url": f"/apply/{active_scheme.id}",
        "checklist_count": len(checklist_items),
        "needs_human_assistance": False,
    }
