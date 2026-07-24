// ai-interview-coach/frontend/src/pages/RegisterPage.tsx
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Link, useNavigate } from 'react-router-dom'
import { useState } from 'react'
import { motion } from 'framer-motion'
import { Mail, Lock, User, AtSign } from 'lucide-react'

import { authService } from '@/services/authService'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

const schema = z.object({
  full_name: z.string().min(2, 'Full name must be at least 2 characters'),
  username: z.string().min(3, 'Username must be at least 3 characters').regex(/^[a-zA-Z0-9_]+$/, 'Only letters, numbers, underscores'),
  email: z.string().email('Enter a valid email'),
  password: z.string()
    .min(8, 'At least 8 characters')
    .regex(/[A-Z]/, 'Must contain an uppercase letter')
    .regex(/[0-9]/, 'Must contain a digit'),
})
type FormValues = z.infer<typeof schema>

export default function RegisterPage() {
  const navigate = useNavigate()
  const [serverError, setServerError] = useState('')
  const [success, setSuccess] = useState(false)

  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<FormValues>({
    resolver: zodResolver(schema),
  })

  const onSubmit = async (data: FormValues) => {
    setServerError('')
    try {
      await authService.register(data)
      setSuccess(true)
      setTimeout(() => navigate('/login'), 2000)
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setServerError(msg ?? 'Registration failed. Please try again.')
    }
  }

  if (success) {
    return (
      <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }}
        className="text-center p-8">
        <div className="text-5xl mb-4">🎉</div>
        <h2 className="text-2xl font-bold text-foreground mb-2">Account created!</h2>
        <p className="text-muted-foreground">Redirecting you to login…</p>
      </motion.div>
    )
  }

  return (
    <div>
      <div className="mb-8">
        <h2 className="text-3xl font-bold text-foreground mb-2">Get started</h2>
        <p className="text-muted-foreground">Create your free AI Interview Coach account</p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        {serverError && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}
            className="p-3 rounded-lg bg-destructive/10 border border-destructive/30 text-destructive text-sm">
            {serverError}
          </motion.div>
        )}

        {[
          { name: 'full_name' as const, label: 'Full Name', icon: User, type: 'text', placeholder: 'John Doe' },
          { name: 'username' as const, label: 'Username', icon: AtSign, type: 'text', placeholder: 'johndoe' },
          { name: 'email' as const, label: 'Email', icon: Mail, type: 'email', placeholder: 'you@example.com' },
          { name: 'password' as const, label: 'Password', icon: Lock, type: 'password', placeholder: '••••••••' },
        ].map(({ name, label, icon: Icon, type, placeholder }) => (
          <div key={name}>
            <label className="block text-sm font-medium text-foreground mb-1.5">{label}</label>
            <div className="relative">
              <Icon className="absolute left-3 top-3 w-4 h-4 text-muted-foreground" />
              <Input {...register(name)} type={type} placeholder={placeholder} className="pl-10" />
            </div>
            {errors[name] && <p className="text-destructive text-xs mt-1">{errors[name]?.message}</p>}
          </div>
        ))}

        <Button type="submit" className="w-full" size="lg" loading={isSubmitting}>
          Create Account
        </Button>

        <p className="text-center text-sm text-muted-foreground">
          Already have an account?{' '}
          <Link to="/login" className="text-primary hover:underline font-medium">Sign in</Link>
        </p>
      </form>
    </div>
  )
}
