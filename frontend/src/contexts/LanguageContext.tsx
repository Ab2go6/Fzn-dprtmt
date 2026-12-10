import React, { createContext, useContext, useState, useEffect, useCallback, ReactNode } from 'react'
import i18n from '../i18n'

type Language = 'fr' | 'ar' | 'en'

interface LanguageMeta {
  code: Language
  name: string
  native: string
  dir: 'ltr' | 'rtl'
  flag: string
}

const LANGUAGES: LanguageMeta[] = [
  { code: 'fr', name: 'French', native: 'Français', dir: 'ltr', flag: '🇫🇷' },
  { code: 'ar', name: 'Arabic', native: 'العربية', dir: 'rtl', flag: '🇲🇦' },
  { code: 'en', name: 'English', native: 'English', dir: 'ltr', flag: '🇬🇧' },
]

interface LanguageContextType {
  language: Language
  languageMeta: LanguageMeta
  availableLanguages: LanguageMeta[]
  setLanguage: (language: Language) => void
  isRTL: boolean
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined)

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [language, setLanguageState] = useState<Language>(() => {
    if (typeof window !== 'undefined') {
      return (localStorage.getItem('language') as Language) || 'fr'
    }
    return 'fr'
  })

  const languageMeta = LANGUAGES.find(l => l.code === language) || LANGUAGES[0]
  const isRTL = languageMeta.dir === 'rtl'

  const setLanguage = useCallback((newLanguage: Language) => {
    setLanguageState(newLanguage)
    localStorage.setItem('language', newLanguage)
    i18n.changeLanguage(newLanguage)

    const meta = LANGUAGES.find(l => l.code === newLanguage) || LANGUAGES[0]
    document.documentElement.setAttribute('dir', meta.dir)
    document.documentElement.setAttribute('lang', newLanguage)

    // Update font family for RTL
    if (meta.dir === 'rtl') {
      document.documentElement.style.fontFamily = '"Noto Sans Arabic", system-ui, sans-serif'
    } else {
      document.documentElement.style.fontFamily = '"Inter", system-ui, sans-serif'
    }
  }, [])

  // Initialize on mount
  useEffect(() => {
    const meta = LANGUAGES.find(l => l.code === language) || LANGUAGES[0]
    document.documentElement.setAttribute('dir', meta.dir)
    document.documentElement.setAttribute('lang', language)
    i18n.changeLanguage(language)
  }, [language])

  return (
    <LanguageContext.Provider value={{
      language,
      languageMeta,
      availableLanguages: LANGUAGES,
      setLanguage,
      isRTL,
    }}>
      {children}
    </LanguageContext.Provider>
  )
}

export function useLanguage() {
  const context = useContext(LanguageContext)
  if (!context) {
    throw new Error('useLanguage must be used within a LanguageProvider')
  }
  return context
}