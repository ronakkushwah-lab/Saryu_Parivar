(function () {
  var STORAGE_KEY = 'sp_lang';

  var TRANSLATIONS = {
    en: {
      nav_home: 'Home',
      nav_matrimonial: 'Matrimonial',
      nav_newspaper: 'Newspaper',
      nav_directory: 'Directory',
      nav_jobs: 'Jobs',
      nav_onboarding: 'Onboarding',
      nav_logout: 'Logout',
      nav_account: 'Account Profile',
      nav_my_profile: 'My Matrimonial Profile',
      btn_save: 'Save',
      btn_submit: 'Submit',
      btn_search: 'Search',
      btn_reset: 'Reset',
      btn_back_login: '← Back to Login',

      home_login_btn: 'Login',
      home_invite_note: 'New members join by invitation from an existing member.',
      home_upcoming_events: 'Upcoming Events',
      home_gallery: 'Samaj Gallery',
      home_testimonials: 'Testimonials',
      login_title: 'Login',
      login_mobile_label: 'Mobile number (10 digits)',
      login_mobile_ph: '10-digit mobile',
      login_password_label: 'Password',
      login_password_ph: 'Your password',
      login_submit: 'Login',
      login_forgot_link: 'Forgot password?',
      login_new_member: 'New member? Use',
      login_first_otp_link: 'First-time OTP',
      otp_first_heading: 'First-time OTP Login',
      otp_reg_mobile_label: 'Registered mobile (10 digits)',
      otp_label: 'OTP',
      otp_ph: '6-digit OTP',
      otp_request_btn: 'Request OTP',
      otp_verify_set_btn: 'Verify OTP & set password',
      forgot_heading: 'Reset Password',
      forgot_hint: 'OTP is sent only to your registered mobile number.',
      forgot_send_btn: 'Send OTP',
      forgot_verify_btn: 'Verify OTP & reset password',

      onboard_title: 'Onboard a new member',
      onboard_subtitle: 'Enter their name and mobile number. They will receive an invite link and finish the full registration themselves after OTP login.',
      onboard_name_label: 'Name',
      onboard_name_ph: 'Full name',
      onboard_phone_label: 'Phone Number',
      onboard_phone_ph: '10-digit mobile',
      onboard_create_btn: 'Create invite',
      onboard_referred_title: 'People you have referred',
      onboard_col_name: 'Name',
      onboard_col_phone: 'Phone',
      onboard_col_profile: 'Profile',
      onboard_col_invite: 'Invite',
      onboard_complete: 'Complete',
      onboard_incomplete: 'Incomplete',
      onboard_whatsapp_btn: 'Send WhatsApp Invite',
      onboard_copy_btn: 'Copy Link',
      onboard_empty: 'No referrals yet.'
    },
    hi: {
      nav_home: 'मुख्य पृष्ठ',
      nav_matrimonial: 'वैवाहिक',
      nav_newspaper: 'पत्रिका',
      nav_directory: 'निर्देशिका',
      nav_jobs: 'रोजगार',
      nav_onboarding: 'आमंत्रण',
      nav_logout: 'लॉग आउट',
      nav_account: 'खाता प्रोफ़ाइल',
      nav_my_profile: 'मेरा वैवाहिक बायोडाटा',
      btn_save: 'सहेजें',
      btn_submit: 'सबमिट करें',
      btn_search: 'खोजें',
      btn_reset: 'रीसेट करें',
      btn_back_login: '← लॉगिन पर वापस जाएं',

      home_login_btn: 'लॉगिन',
      home_invite_note: 'नए सदस्य किसी मौजूदा सदस्य के आमंत्रण से जुड़ते हैं।',
      home_upcoming_events: 'आगामी कार्यक्रम',
      home_gallery: 'समाज गैलरी',
      home_testimonials: 'सदस्य अनुभव',
      login_title: 'लॉगिन',
      login_mobile_label: 'मोबाइल नंबर (10 अंक)',
      login_mobile_ph: '10 अंकों का मोबाइल नंबर',
      login_password_label: 'पासवर्ड',
      login_password_ph: 'अपना पासवर्ड दर्ज करें',
      login_submit: 'लॉगिन करें',
      login_forgot_link: 'पासवर्ड भूल गए?',
      login_new_member: 'नए सदस्य हैं? उपयोग करें',
      login_first_otp_link: 'पहली बार OTP',
      otp_first_heading: 'पहली बार OTP लॉगिन',
      otp_reg_mobile_label: 'पंजीकृत मोबाइल (10 अंक)',
      otp_label: 'OTP',
      otp_ph: '6 अंकों का OTP',
      otp_request_btn: 'OTP प्राप्त करें',
      otp_verify_set_btn: 'OTP सत्यापित करें और पासवर्ड सेट करें',
      forgot_heading: 'पासवर्ड रीसेट करें',
      forgot_hint: 'OTP केवल आपके पंजीकृत मोबाइल नंबर पर भेजा जाएगा।',
      forgot_send_btn: 'OTP भेजें',
      forgot_verify_btn: 'OTP सत्यापित करें और पासवर्ड बदलें',

      onboard_title: 'नए सदस्य को आमंत्रित करें',
      onboard_subtitle: 'उनका नाम और मोबाइल नंबर दर्ज करें। उन्हें एक आमंत्रण लिंक मिलेगा जिससे वे OTP लॉगिन के बाद पंजीकरण पूरा करेंगे।',
      onboard_name_label: 'नाम',
      onboard_name_ph: 'पूरा नाम',
      onboard_phone_label: 'मोबाइल नंबर',
      onboard_phone_ph: '10 अंकों का मोबाइल नंबर',
      onboard_create_btn: 'आमंत्रण बनाएं',
      onboard_referred_title: 'आपके द्वारा आमंत्रित सदस्य',
      onboard_col_name: 'नाम',
      onboard_col_phone: 'फ़ोन',
      onboard_col_profile: 'प्रोफ़ाइल',
      onboard_col_invite: 'आमंत्रण',
      onboard_complete: 'पूर्ण',
      onboard_incomplete: 'अपूर्ण',
      onboard_whatsapp_btn: 'WhatsApp पर भेजें',
      onboard_copy_btn: 'लिंक कॉपी करें',
      onboard_empty: 'अभी तक कोई आमंत्रण नहीं है।'
    }
  };

  // Bidirectional [English, Hindi, ...bilingualAliases] pairs for all templates
  var PHRASE_PAIRS = [
    // Common & Navigation
    ['Home', 'मुख्य पृष्ठ', 'Home (मुख्य पृष्ठ)'],
    ['Matrimonial', 'वैवाहिक', 'Matrimonial (वैवाहिक)', 'वैवाहिक मंच (Matrimonial)'],
    ['Newspaper', 'पत्रिका', 'Newspaper (पत्रिका)', 'Newspaper (समाचार पत्र)', 'समाज पत्रिका'],
    ['Directory', 'निर्देशिका', 'Directory (निर्देशिका)', 'Directory (परिवार निर्देशिका)', 'परिवार निर्देशिका'],
    ['Jobs', 'रोजगार', 'Jobs (रोजगार)'],
    ['Onboarding', 'आमंत्रण', 'Onboarding (आमंत्रण)'],
    ['Logout', 'लॉग आउट', 'Logout (लॉग आउट)'],
    ['Account', 'खाता'],
    ['Account Profile', 'खाता प्रोफ़ाइल'],
    ['Edit Account Profile', 'खाता प्रोफ़ाइल संपादित करें'],
    ['Save Account Profile', 'खाता प्रोफ़ाइल सहेजें'],
    ['Complete your profile', 'अपनी प्रोफ़ाइल पूरी करें'],
    ['Set your password', 'अपना पासवर्ड सेट करें'],
    ['New password', 'नया पासवर्ड'],
    ['Confirm password', 'पासवर्ड की पुष्टि करें'],
    ['Save password & continue', 'पासवर्ड सहेजें और आगे बढ़ें'],
    ['Use first-time OTP login to set your password.', 'अपना पासवर्ड सेट करने के लिए पहली बार OTP लॉगिन का उपयोग करें।'],
    ['Use at least 8 characters with letters, numbers, and a special character.', 'अक्षरों, संख्याओं और विशेष चिह्न के साथ कम से कम 8 अक्षरों का उपयोग करें।'],
    ['Back to Home', 'मुख्य पृष्ठ पर वापस'],
    ['Back', 'वापस'],
    ['Close', 'बंद करें', 'बंद करें (Close)'],
    ['Cancel', 'रद्द करें'],
    ['Submit', 'सबमिट करें'],
    ['Save', 'सहेजें'],
    ['Reset', 'रीसेट', 'रीसेट (Clear)'],
    ['Clear', 'साफ़ करें'],
    ['Search', 'खोजें', 'खोजें (Filter)'],
    ['Search...', 'खोजें...'],
    ['Filter', 'फ़िल्टर'],
    ['Select', 'चुनें'],
    ['Yes', 'हाँ'],
    ['No', 'नहीं'],
    ['Any', 'कोई भी'],
    ['Open', 'खुला'],
    ['Closed', 'बंद'],
    ['Free', 'निःशुल्क'],
    ['Apply', 'आवेदन करें', 'आवेदन करें (Apply)'],
    ['Send', 'भेजें', 'भेजें (Send)'],

    // Homepage
    ['Upcoming Events', 'आगामी कार्यक्रम', 'आगामी आयोजन', 'आगामी समाज कार्यक्रम'],
    ['Promotions', 'प्रचार एवं विज्ञापन'],
    ['Testimonials', 'सदस्य अनुभव'],
    ['No upcoming events.', 'कोई आगामी कार्यक्रम दर्ज नहीं है।'],
    ['Saryu Parivar', 'सरयूपारीण परिवार'],
    ['Saryu Brahmin Family', 'सरयूपारीण ब्राह्मण परिवार'],
    ['All India Saryuparin Brahmin Samaj', 'अखिल भारतीय सरयूपारीण ब्राह्मण समाज'],

    // Dashboard Home
    ['Registered Members', 'पंजीकृत सदस्य'],
    ['Matrimonial Profiles', 'वैवाहिक प्रत्याशी', 'वैवाहिक प्रोफाइल'],
    ['Matrimonial Biodata Status', 'वैवाहिक बायोडाटा स्थिति'],
    ['Profile Active', 'प्रोफाइल सक्रिय', 'प्रोफाइल सक्रिय (Active)'],
    ['Profile Incomplete', 'प्रोफाइल अपूर्ण'],
    ['Key Services & Sections', 'प्रमुख सेवाएं व अनुभाग'],
    ['Direct access to all main sections of Saryu Brahmin Samaj', 'सरयूपारीण ब्राह्मण समाज के सभी मुख्य पृष्ठों पर सीधे पहुँचें'],
    ['Edit Biodata →', 'बायोडाटा संपादित करें →', 'बायोडाटा संपादित करें &rarr;'],
    ['Create Biodata', '+ बायोडाटा बनाएं'],
    ['Open Directory →', 'निर्देशिका खोलें →', 'Open Directory (सदस्य खोजें) &rarr;'],
    ['Read Newspaper →', 'पत्रिका पढ़ें →', 'Read Newspaper (पत्रिका पढ़ें) &rarr;'],
    ['Where Our Members Are', 'समाज कहाँ-कहाँ है (Where our members are)'],
    ['Recent Matrimonial Profiles', 'नवीनतम वैवाहिक प्रत्याशी', 'नवीनतम वैवाहिक प्रत्याशी (Recent Profiles)'],
    ['Recently Registered Biodata', 'हाल ही में पंजीकृत बायोडाटा'],
    ['View All Members', 'सभी सदस्य देखें'],
    ['No profiles available.', 'कोई प्रत्याशी उपलब्ध नहीं है।'],

    // Matrimonial (all-profiles-new & profile-new)
    ['All Profiles', 'सभी बायोडाटा', 'All Profiles (सभी बायोडाटा)'],
    ['My Profile', 'मेरा बायोडाटा', 'वैवाहिक प्रोफाइल (My Profile)'],
    ['My Matrimonial Profile', 'मेरा वैवाहिक बायोडाटा'],
    ['Go to Matrimonial Profile', 'वैवाहिक प्रोफ़ाइल पर जाएं'],
    ['Edit Profile', 'प्रोफ़ाइल संपादित करें'],
    ['Create Profile', 'प्रोफ़ाइल बनाएं'],
    ['Candidate Form', 'वैवाहिक प्रत्याशी फॉर्म'],
    ['Find matching profiles from Saryu Parivar', 'सरयूपारीण परिवार से उपयुक्त जीवनसाथी खोजें'],
    ["I'm looking for", 'मैं तलाश कर रहा/रही हूँ'],
    ['Bride', 'वधु'],
    ['Groom', 'वर'],
    ['Aged', 'आयु'],
    ['yrs', 'वर्ष'],
    ['More Filters', 'अधिक फ़िल्टर'],
    ['All gotras', 'सभी गोत्र'],
    ['All locations', 'सभी स्थान'],
    ['All professions', 'सभी व्यवसाय'],
    ['All education', 'सभी शिक्षा'],
    ['Any status', 'कोई भी स्थिति'],
    ['No profiles found', 'कोई प्रोफ़ाइल नहीं मिली'],
    ['Try adjusting the filters and search again.', 'कृपया फ़िल्टर बदलकर पुनः खोजें।'],
    ['Express Interest', 'रुचि व्यक्त करें'],
    ['Gender', 'लिंग'],
    ['Male', 'पुरुष'],
    ['Female', 'महिला'],
    ['Gotra', 'गोत्र'],
    ['Education', 'शिक्षा'],
    ['Occupation', 'व्यवसाय'],
    ['Profession / Occupation', 'व्यवसाय / पेशा'],
    ['Annual Income', 'वार्षिक आय'],
    ['Income', 'आय'],
    ['Height', 'ऊँचाई'],
    ['Color (Complexion)', 'रंग'],
    ['Manglik', 'मांगलिक'],
    ['Marital / Special Status', 'वैवाहिक / विशेष स्थिति'],
    ['Father', 'पिता'],
    ["Father's Name", 'पिता का नाम', "पिता का नाम / Father's name"],
    ["Father's/Guardian's Occupation", 'पिता / पालक का व्यवसाय'],
    ['DOB', 'जन्म दिनांक'],
    ['Place of Birth', 'जन्म स्थान'],
    ['Location', 'स्थान', 'स्थान (Location)'],
    ['Contact', 'संपर्क'],
    ['Mobile:', 'मोबाइल:'],
    ['Mobile Number', 'मोबाइल नंबर'],
    ['Phone Number', 'फ़ोन नंबर'],
    ['Email', 'ईमेल', 'ईमेल / Email'],
    ['WhatsApp', 'व्हाट्सएप', "What's App"],
    ['Upload Picture Here', 'यहाँ फ़ोटो अपलोड करें'],
    ['Profile photo', 'प्रोफ़ाइल फ़ोटो'],
    ['Candidate\'s Name', 'प्रत्याशी का नाम'],
    ['First Name', 'प्रथम नाम', 'नाम / First name'],
    ['Last Name', 'उपनाम', 'उपनाम / Last name'],
    ['Native Village', 'मूल निवासी गाँव', 'मूल निवासी गाँव (Native Village)', 'मूल निवासी गाँव / Native village'],
    ['District', 'जिला', 'जिला (District)', 'जिला / District'],
    ['Tehsil', 'तहसील', 'तहसील (Tehsil)', 'तहसील / Tehsil'],
    ['Dist.', 'जिला'],
    ['Pin', 'पिन'],
    ['Current Address', 'वर्तमान पता', 'वर्तमान पता / Current address'],
    ['Residential Address', 'निवास का पता'],
    ['Business Address', 'व्यवसाय का पता', 'व्यवसाय का पता / Business address'],
    ['10-digit Business Phone', '10 अंकों का व्यवसाय फ़ोन'],
    ['Preference for Bride/Groom', 'वर/वधु हेतु प्राथमिकता'],
    ['If the applicant is a Widower, Widow, Disabled, Divorced, please clearly write in the box', 'यदि प्रत्याशी विधुर, विधवा, दिव्यांग या तलाकशुदा हैं, तो कृपया बॉक्स में स्पष्ट लिखें'],

    // Directory
    ['Community Directory', 'सरयूपारीण परिवार निर्देशिका (Community Directory)', 'सरयूपारीण परिवार निर्देशिका'],
    ['Member Directory', 'सदस्य निर्देशिका'],
    ['Search members in the directory', 'निर्देशिका में स्वजनों को खोजें'],
    ['All Villages', 'सभी गाँव (All Villages)'],
    ['All Districts', 'सभी जिले (All Districts)'],
    ['All Tehsils', 'सभी तहसील (All Tehsils)'],
    ['No members found', 'कोई सदस्य नहीं मिला'],
    ['Please try a different search term or filter.', 'कृपया भिन्न खोज शब्द अथवा फ़िल्टर का चयन करें।'],
    ['Verified Member', 'मान्य सदस्य'],
    ['Phone not available', 'फ़ोन नंबर उपलब्ध नहीं'],
    ['Search by name, father name, village, district, tehsil or phone...', 'नाम, पिता का नाम, मूल गाँव, जिला, तहसील या फ़ोन नंबर से खोजें...'],

    // Newspaper
    ['Community E-Newspaper & Magazine', 'ई-समाचार पत्र एवं पत्रिका'],
    ['Latest Edition', 'नवीनतम संस्करण'],
    ['Read Now', 'अभी पढ़ें'],
    ['Read E-Paper', 'ई-पेपर पढ़ें'],
    ['Download Full Edition', 'पूर्ण अंक डाउनलोड करें'],
    ['Full Screen', 'पूर्ण स्क्रीन'],
    ['Digital E-Paper Viewer', 'ई-पत्रिका ऑनलाइन पाठक (Digital E-Paper Viewer)'],
    ['Editions Archive', 'पत्रिका अंक संग्रह (Editions Archive)'],
    ['All Editions', 'सभी अंक'],
    ['Previous Editions', 'पिछले अंक'],
    ['Select Year:', 'वर्ष चुनें:'],
    ['Send an article', 'अगले अंक के लिए लेख भेजें (Send an article)', 'अगले अंक के लिए लेख भेजें', '(Send an article)'],
    ['My article requests', 'मेरे लेख अनुरोध (My article requests)'],
    ['Short topic', 'संक्षिप्त विषय (Short topic)'],
    ['Full article', 'विस्तृत लेख (Full article)'],
    ['Pictures (up to 4)', 'तस्वीरें (Pictures, up to 4)'],
    ['Submit for review', 'समीक्षा के लिए भेजें (Submit for review)'],
    ['Article title', 'लेख का शीर्षक / Article title'],
    ['Write the full article', 'पूरा लेख यहाँ लिखें / Write the full article'],
    ['Editorial Articles', 'संपादकीय आलेख'],

    // Jobs
    ['Community Job Portal', 'समाज रोजगार पोर्टल (Job Portal)'],
    ['Post a Job', '+ नौकरी पोस्ट करें (Post a job)', 'नई नौकरी पोस्ट करें (Post a job)'],
    ['My Posts', 'मेरी पोस्ट (My posts)'],
    ['Publish Job', 'नौकरी प्रकाशित करें'],
    ['Role', 'भूमिका (Role)'],
    ['Organisation', 'संस्था (Organisation)'],
    ['Location', 'स्थान (Location)'],
    ['Description', 'विवरण'],
    ['Full time', 'पूर्णकालिक (Full time)'],
    ['Part time', 'अंशकालिक (Part time)'],
    ['Contract', 'अनुबंध (Contract)'],
    ['Work from home', 'घर से काम (Work from home)'],
    ['Application Form', 'आवेदन फ़ॉर्म (Application form)'],
    ['Submit Application', 'आवेदन भेजें'],
    ['View Applicants', 'आवेदन देखें'],
    ['Close Job', 'पद बंद करें'],
    ['Reopen Job', 'पद फिर खोलें'],
    ['← All Jobs', '← सभी नौकरियाँ'],
    ['Back to Job', 'नौकरी पर वापस'],
    ['No open jobs right now.', 'अभी कोई खुली नौकरी नहीं है।'],
    ['No applications yet.', 'अभी कोई आवेदन नहीं आया।'],
    ['You have already applied for this job.', 'आप इस नौकरी के लिए आवेदन कर चुके हैं।'],
    ['This position is now closed.', 'यह पद अब बंद है।'],
    ['Open Resume', 'रिज्यूमे खोलें'],
    ['Write about work, experience and timings', 'काम, अनुभव और समय के बारे में लिखें'],
    ['e.g. Accountant', 'जैसे Accountant'],
    ['e.g. Indore / Work from home', 'जैसे Indore / Work from home'],
    ['+ Add Question', '+ प्रश्न जोड़ें'],

    // Footer
    ['Copyright © 2024 Saryu Parivar. All Rights Reserved.', 'कॉपीराइट © 2024 सरयूपारीण परिवार। सर्वाधिकार सुरक्षित।'],
    ['Copyright © 2026 Saryu Parivar. All Rights Reserved.', 'Copyright © 2026 सरयूपारीण ब्राह्मण परिवार (Saryu Pariwar). सर्वाधिकार सुरक्षित।']
  ];

  // Build bidirectional lookup maps
  var PHRASE_MAP = {};
  PHRASE_PAIRS.forEach(function (entry) {
    var en = entry[0];
    var hi = entry[1];
    var obj = { en: en, hi: hi };
    for (var i = 0; i < entry.length; i++) {
      var k = entry[i].trim();
      if (k) PHRASE_MAP[k] = obj;
    }
  });

  function lookupPhrase(raw, lang) {
    var trimmed = raw.trim();
    if (!trimmed) return null;

    var suffix = '';
    var core = trimmed;
    var last = trimmed.slice(-1);
    if (last === ':' || last === '*') {
      core = trimmed.slice(0, -1).trim();
      suffix = last;
    }

    var match = PHRASE_MAP[trimmed] || PHRASE_MAP[core];
    if (!match) return null;

    var translated = match[lang];
    if (!translated) return null;
    if (PHRASE_MAP[trimmed]) return translated;
    return translated + suffix;
  }

  function getLang() {
    try {
      var saved = localStorage.getItem(STORAGE_KEY);
      return saved === 'hi' ? 'hi' : 'en';
    } catch (e) {
      return 'en';
    }
  }

  function applyTranslations(lang) {
    var dict = TRANSLATIONS[lang] || TRANSLATIONS.en;
    document.documentElement.lang = lang;

    // 1. Explicit data-i18n attributes
    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      var key = el.getAttribute('data-i18n');
      if (dict[key]) el.textContent = dict[key];
    });

    document.querySelectorAll('[data-i18n-placeholder]').forEach(function (el) {
      var key = el.getAttribute('data-i18n-placeholder');
      if (dict[key]) el.setAttribute('placeholder', dict[key]);
    });

    // 2. Placeholders across all inputs/textareas without explicit data-i18n-placeholder
    document.querySelectorAll('input[placeholder], textarea[placeholder]').forEach(function (el) {
      if (el.hasAttribute('data-i18n-placeholder')) return;
      if (el._spOrigPh === undefined) el._spOrigPh = el.getAttribute('placeholder') || '';
      var tr = lookupPhrase(el._spOrigPh, lang);
      if (tr) {
        el.setAttribute('placeholder', tr);
      } else if (lang === 'en') {
        el.setAttribute('placeholder', el._spOrigPh);
      }
    });

    // 3. Text nodes across the page (skips script/style/textarea and explicit [data-i18n] elements)
    if (document.body && document.createTreeWalker) {
      var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
        acceptNode: function (node) {
          var parent = node.parentNode;
          if (!parent || !parent.tagName) return NodeFilter.FILTER_REJECT;
          var tag = parent.tagName;
          if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'TEXTAREA' || tag === 'NOSCRIPT') {
            return NodeFilter.FILTER_REJECT;
          }
          if (parent.closest && parent.closest('[data-i18n], [data-lang-toggle]')) {
            return NodeFilter.FILTER_REJECT;
          }
          if (!node.nodeValue || !node.nodeValue.trim()) {
            return NodeFilter.FILTER_REJECT;
          }
          return NodeFilter.FILTER_ACCEPT;
        }
      });

      var textNode;
      while ((textNode = walker.nextNode())) {
        if (textNode._spOrig === undefined) {
          textNode._spOrig = textNode.nodeValue;
        }
        var orig = textNode._spOrig;
        var norm = orig.replace(/\s+/g, ' ').trim();
        var translated = lookupPhrase(norm, lang);
        if (translated) {
          var lead = orig.match(/^\s*/)[0];
          var trail = orig.match(/\s*$/)[0];
          textNode.nodeValue = lead + translated + trail;
        } else {
          textNode.nodeValue = orig;
        }
      }
    }

    // 4. Update toggle button visual state
    document.querySelectorAll('[data-lang-toggle]').forEach(function (btn) {
      var enSpan = btn.querySelector('[data-lang-opt="en"]');
      var hiSpan = btn.querySelector('[data-lang-opt="hi"]');
      if (enSpan && hiSpan) {
        if (lang === 'hi') {
          hiSpan.style.background = '#EA6A1A';
          hiSpan.style.color = '#ffffff';
          enSpan.style.background = 'transparent';
          enSpan.style.color = '#475569';
        } else {
          enSpan.style.background = '#EA6A1A';
          enSpan.style.color = '#ffffff';
          hiSpan.style.background = 'transparent';
          hiSpan.style.color = '#475569';
        }
      }
    });
  }

  function setLang(lang) {
    var target = lang === 'hi' ? 'hi' : 'en';
    try {
      localStorage.setItem(STORAGE_KEY, target);
    } catch (e) {}
    applyTranslations(target);
  }

  function toggleLang() {
    setLang(getLang() === 'hi' ? 'en' : 'hi');
  }

  window.SaryuI18n = {
    getLang: getLang,
    setLang: setLang,
    toggleLang: toggleLang,
    apply: function () { applyTranslations(getLang()); }
  };

  document.addEventListener('DOMContentLoaded', function () {
    applyTranslations(getLang());
    document.querySelectorAll('[data-lang-toggle]').forEach(function (btn) {
      btn.addEventListener('click', toggleLang);
    });
  });
})();
