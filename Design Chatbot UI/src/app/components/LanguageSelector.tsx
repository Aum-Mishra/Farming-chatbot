import { Globe } from 'lucide-react';
import { motion } from 'motion/react';

interface LanguageSelectorProps {
  selectedLanguage: string;
  onLanguageChange: (language: string) => void;
}

const LANGUAGES = {
  en: { name: 'English', native: 'English', flag: '🇺🇸' },
  hi: { name: 'Hindi', native: 'हिंदी', flag: '🇮🇳' },
  ta: { name: 'Tamil', native: 'தமிழ்', flag: '🇮🇳' },
  te: { name: 'Telugu', native: 'తెలుగు', flag: '🇮🇳' },
  mr: { name: 'Marathi', native: 'मराठी', flag: '🇮🇳' },
  pa: { name: 'Punjabi', native: 'ਪੰਜਾਬੀ', flag: '🇮🇳' },
  gu: { name: 'Gujarati', native: 'ગુજરાતી', flag: '🇮🇳' },
  kn: { name: 'Kannada', native: 'ಕನ್ನಡ', flag: '🇮🇳' },
  ml: { name: 'Malayalam', native: 'മലയാളം', flag: '🇮🇳' },
};

export function LanguageSelector({ selectedLanguage, onLanguageChange }: LanguageSelectorProps) {
  const handleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const lang = e.target.value;
    onLanguageChange(lang);
    localStorage.setItem('chatbot_language', lang);
  };

  return (
    <motion.div
      className="flex items-center gap-3 px-4 py-2 rounded-lg"
      style={{ backgroundColor: 'var(--teal-600)', color: 'white' }}
      whileHover={{ scale: 1.02 }}
    >
      <Globe className="w-5 h-5" />
      <select
        value={selectedLanguage}
        onChange={handleChange}
        className="bg-transparent text-white font-medium cursor-pointer border-none outline-none"
        style={{
          backgroundColor: 'rgba(255,255,255,0.1)',
          padding: '4px 8px',
          borderRadius: '4px',
        }}
      >
        {Object.entries(LANGUAGES).map(([code, lang]) => (
          <option
            key={code}
            value={code}
            style={{ backgroundColor: 'var(--zinc-900)', color: 'white' }}
          >
            {lang.flag} {lang.native} ({lang.name})
          </option>
        ))}
      </select>
      <span className="text-xs opacity-75">
        {LANGUAGES[selectedLanguage as keyof typeof LANGUAGES]?.native}
      </span>
    </motion.div>
  );
}
