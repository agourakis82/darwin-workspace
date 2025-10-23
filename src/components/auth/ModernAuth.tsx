"use client"

import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { Eye, EyeOff, Lock, User, Sparkles, Shield, ArrowRight, Brain, Zap } from 'lucide-react'
import { cn } from '@/lib/utils'
import type { AuthResult, LoginData } from '@/hooks/useAuth'

interface LoginFormData extends Pick<LoginData, 'username' | 'password'> {}

interface ModernAuthProps {
  onLogin: (credentials: LoginData) => Promise<AuthResult>
  isLoading?: boolean
}

export const ModernAuth: React.FC<ModernAuthProps> = ({
  onLogin,
  isLoading = false
}) => {
  const [showPassword, setShowPassword] = useState(false)
  const [formData, setFormData] = useState<LoginFormData>({
    username: '',
    password: ''
  })
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [loading, setLoading] = useState(false)
  const isSubmitting = loading || isLoading

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setErrors({})
    setLoading(true)
    
    const validation: Record<string, string> = {}
    
    if (!formData.username?.trim()) {
      validation.username = 'Usuário é obrigatório'
    }
    
    if (!formData.password) {
      validation.password = 'Senha é obrigatória'
    }
    
    if (Object.keys(validation).length > 0) {
      setErrors(validation)
      setLoading(false)
      return
    }
    
    try {
      const result = await onLogin({
        username: formData.username.trim(),
        password: formData.password
      })

      if (!result.success) {
        setErrors(prev => ({
          ...prev,
          general: result.error || 'Não foi possível realizar o login'
        }))
      }
    } catch (error) {
      setErrors({ general: 'Erro de autenticação. Tente novamente.' })
    } finally {
      setLoading(false)
    }
  }

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target
    setFormData(prev => ({ ...prev, [name]: value }))
    
    const field = name as keyof LoginFormData | 'general'
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: '' }))
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center relative overflow-hidden p-4">
      {/* Modern Background */}
      <div className="absolute inset-0">
        <div className="absolute inset-0 bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100 dark:from-slate-950 dark:via-blue-950 dark:to-indigo-950" />
        
        {/* Animated Elements */}
        <motion.div
          animate={{
            scale: [1, 1.2, 1],
            rotate: [0, 180, 360],
          }}
          transition={{
            duration: 20,
            repeat: Infinity,
            ease: "linear"
          }}
          className="absolute top-1/4 left-1/4 w-96 h-96 bg-gradient-to-r from-blue-400/10 to-purple-400/10 rounded-full blur-3xl"
        />
        <motion.div
          animate={{
            scale: [1.2, 1, 1.2],
            rotate: [360, 180, 0],
          }}
          transition={{
            duration: 25,
            repeat: Infinity,
            ease: "linear"
          }}
          className="absolute bottom-1/4 right-1/4 w-80 h-80 bg-gradient-to-r from-purple-400/10 to-pink-400/10 rounded-full blur-3xl"
        />
      </div>

      {/* Main Content */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="relative z-10 w-full max-w-md"
      >
        {/* Auth Card */}
        <div className="glass-card p-8">
          {/* Header */}
          <div className="text-center mb-8">
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.2, type: "spring", stiffness: 200 }}
              className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-r from-blue-500 to-purple-500 rounded-3xl mb-6 shadow-2xl"
            >
              <Brain className="w-10 h-10 text-white" />
            </motion.div>
            
            <motion.h1
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.3 }}
              className="text-4xl font-bold gradient-text mb-3"
            >
              DARWIN AI
            </motion.h1>
            
            <motion.p
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.4 }}
              className="text-muted-foreground text-lg"
            >
              Plataforma de Pesquisa Inteligente
            </motion.p>
          </div>

        <motion.form
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.3 }}
          onSubmit={handleSubmit}
          className="space-y-6"
        >
          <div>
            <label htmlFor="username" className="block text-sm font-semibold mb-3">
              Usuário
            </label>
            <div className="relative">
              <User className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-muted-foreground" />
              <input
                type="text"
                id="username"
                name="username"
                value={formData.username}
                onChange={handleInputChange}
                className={cn(
                  'form-input pl-12 h-14 text-lg',
                  errors.username && 'border-red-500 focus:ring-red-500'
                )}
                placeholder="agourakis"
                autoComplete="username"
              />
            </div>
            {errors.username && (
              <p className="text-red-500 text-sm mt-2">{errors.username}</p>
            )}
          </div>

          <div>
            <label htmlFor="password" className="block text-sm font-semibold mb-3">
              Senha
            </label>
            <div className="relative">
              <Lock className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-muted-foreground" />
              <input
                type={showPassword ? 'text' : 'password'}
                id="password"
                name="password"
                value={formData.password}
                onChange={handleInputChange}
                className={cn(
                  'form-input pl-12 pr-12 h-14 text-lg',
                  errors.password && 'border-red-500 focus:ring-red-500'
                )}
                placeholder="••••••••"
                autoComplete="current-password"
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-4 top-1/2 transform -translate-y-1/2 text-muted-foreground hover:text-foreground transition-colors"
              >
                {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
              </button>
            </div>
            {errors.password && (
              <p className="text-red-500 text-sm mt-2">{errors.password}</p>
            )}
          </div>

          {errors.general && (
            <div className="p-4 bg-red-50 dark:bg-red-950/20 border border-red-200 dark:border-red-800 rounded-xl">
              <p className="text-red-600 dark:text-red-400 text-sm font-medium">
                {errors.general}
              </p>
            </div>
          )}

          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            type="submit"
            disabled={isSubmitting}
            className="btn-primary w-full h-14 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isSubmitting ? (
              <div className="flex items-center justify-center">
                <div className="loading-spinner mr-3" />
                Entrando...
              </div>
            ) : (
              <div className="flex items-center justify-center">
                Entrar na Plataforma
                <ArrowRight className="w-5 h-5 ml-3" />
              </div>
            )}
          </motion.button>
        </motion.form>

          {/* Demo Info */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.6 }}
            className="mt-8 p-6 bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-950/20 dark:to-purple-950/20 border border-blue-200 dark:border-blue-800 rounded-2xl"
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="p-2 bg-blue-100 dark:bg-blue-900 rounded-lg">
                <Zap className="w-5 h-5 text-blue-600 dark:text-blue-400" />
              </div>
              <span className="text-lg font-semibold text-blue-700 dark:text-blue-300">
                Modo Demonstração
              </span>
            </div>
            <p className="text-blue-600 dark:text-blue-400 leading-relaxed">
              Utilize as credenciais configuradas no backend DARWIN
              <br />
              <span className="font-semibold">Variáveis:</span> <code className="mx-1">AUTH_USERNAME</code> · <code className="mx-1">AUTH_PASSWORD</code>
            </p>
          </motion.div>
        </div>

        {/* Footer */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.8 }}
          className="text-center mt-8"
        >
          <p className="text-muted-foreground font-medium">
            © 2024 Dr. Demetrios Chiuratto Agourakis
          </p>
          <p className="text-muted-foreground text-sm mt-2">
            AGOURAKIS MED RESEARCH - Plataforma de Pesquisa Inteligente
          </p>
        </motion.div>
      </motion.div>
    </div>
  )
}

export default ModernAuth
