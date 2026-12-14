(function () {
  var STORAGE_KEY = 'sp_lang';

  var TRANSLATIONS = {
    en: {
      // Navigation & Common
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

      // Homepage & Login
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

      // Set Password / Complete Profile / Edit Account
      set_pass_title: 'Set your password',
      new_password: 'New password',
      confirm_password: 'Confirm password',
      save_password: 'Save password',
      complete_profile_title: 'Complete Your Profile',
      edit_account_title: 'Edit Account Profile',
      save_changes: 'Save Changes',

      // Dashboard Home
      dash_welcome: 'Welcome to Saryu Parivar',
      dash_quick_links: 'Quick Access',
      dash_matrimonial_desc: 'Browse & manage matrimonial biodata',
      dash_directory_desc: 'Find community members by village, tehsil & district',
      dash_newspaper_desc: 'Read community e-paper & submit articles',
      dash_jobs_desc: 'Explore & share job opportunities',
      dash_onboarding_desc: 'Invite new members to Saryu Parivar',

      // Onboarding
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
      onboard_empty: 'No referrals yet.',

      // Matrimonial / Directory / Newspaper / Jobs
      matrimonial_title: 'Matrimonial Profiles',
      my_biodata_btn: 'My Biodata',
      directory_title: 'Community Directory',
      newspaper_title: 'Community Newspaper',
      jobs_title: 'Job Vacancies',
      post_job_btn: 'Post a Job'
    },
    hi: {
      // Navigation & Common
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

      // Homepage & Login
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

      // Set Password / Complete Profile / Edit Account
      set_pass_title: 'अपना पासवर्ड सेट करें',
      new_password: 'नया पासवर्ड',
      confirm_password: 'पासवर्ड की पुष्टि करें',
      save_password: 'पासवर्ड सहेजें',
      complete_profile_title: 'अपनी प्रोफ़ाइल पूरी करें',
      edit_account_title: 'खाता प्रोफ़ाइल संपादित करें',
      save_changes: 'बदलाव सहेजें',

      // Dashboard Home
      dash_welcome: 'सरयूपारीण परिवार में आपका स्वागत है',
      dash_quick_links: 'त्वरित सेवाएं',
      dash_matrimonial_desc: 'वैवाहिक बायोडाटा देखें और जोड़ें',
      dash_directory_desc: 'गांव, तहसील और जिले के अनुसार सदस्य खोजें',
      dash_newspaper_desc: 'समाज पत्रिका पढ़ें और लेख भेजें',
      dash_jobs_desc: 'रोजगार के अवसर देखें और साझा करें',
      dash_onboarding_desc: 'नए सदस्यों को आमंत्रित करें',

      // Onboarding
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
      onboard_empty: 'अभी तक कोई आमंत्रण नहीं है।',

      // Matrimonial / Directory / Newspaper / Jobs
      matrimonial_title: 'वैवाहिक परिचय',
      my_biodata_btn: 'मेरा बायोडाटा',
      directory_title: 'परिवार निर्देशिका',
      newspaper_title: 'समाज पत्रिका',
      jobs_title: 'रोजगार अवसर',
      post_job_btn: 'नई नौकरी जोड़ें'
    }
  };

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

    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      var key = el.getAttribute('data-i18n');
      if (dict[key]) el.textContent = dict[key];
    });

    document.querySelectorAll('[data-i18n-placeholder]').forEach(function (el) {
      var key = el.getAttribute('data-i18n-placeholder');
      if (dict[key]) el.setAttribute('placeholder', dict[key]);
    });

    // Auto-translate sidebar menu items across all dashboard pages
    var menuMap = [
      ['Home', 'nav_home'],
      ['Matrimonial', 'nav_matrimonial'],
      ['Newspaper', 'nav_newspaper'],
      ['Directory', 'nav_directory'],
      ['Jobs', 'nav_jobs'],
      ['Onboarding', 'nav_onboarding'],
      ['Logout', 'nav_logout']
    ];
    document.querySelectorAll('#menu .menu-title span').forEach(function (span) {
      var raw = span.getAttribute('data-i18n-raw') || span.textContent.trim();
      if (!span.getAttribute('data-i18n-raw')) span.setAttribute('data-i18n-raw', raw);
      for (var i = 0; i < menuMap.length; i++) {
        if (raw.indexOf(menuMap[i][0]) === 0 && dict[menuMap[i][1]]) {
          span.textContent = dict[menuMap[i][1]];
          break;
        }
      }
    });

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
