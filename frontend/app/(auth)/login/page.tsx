"use client"

import { useState } from "react"
import Link from "next/link"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { Eye, EyeOff, Loader2 } from "lucide-react"
import { useAuth } from "@/context/auth-context"
import { loginSchema, type LoginFormData } from "@/lib/validators"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Checkbox } from "@/components/ui/checkbox"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { OAuthButtons } from "@/components/auth/oauth-buttons"

export default function LoginPage() {
  const [showPassword, setShowPassword] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const { login } = useAuth()

  const {
    register,
    handleSubmit,
    formState: { errors },
    setValue,
    watch,
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      rememberMe: false,
    },
  })

  const rememberMe = watch("rememberMe")

  const onSubmit = async (data: LoginFormData) => {
    setIsLoading(true)
    try {
      const result = await login(data)
      if (result.requiresTwoFactor) {
        // Redirect will be handled by the auth context
      }
    } catch (error) {
      console.error("Login error:", error)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-4">
      <Card className="w-full max-w-md border-[var(--separator)] shadow-lg">
        <CardHeader className="space-y-2 text-center">
          <CardTitle className="text-[28px] font-semibold leading-[34px] tracking-[0.36px]">Welcome Back</CardTitle>
          <CardDescription className="text-[15px] leading-[20px] tracking-[-0.24px] text-[var(--label-secondary)]">
            Sign in to your account to continue
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
            <div className="space-y-2">
              <Label htmlFor="email" className="text-[13px] font-normal text-[var(--label-secondary)]">
                Email
              </Label>
              <Input
                id="email"
                type="email"
                placeholder="you@example.com"
                className="h-11 rounded-[10px] border-[var(--separator)] bg-[var(--fill-tertiary)] text-[17px] placeholder:text-[var(--label-tertiary)] focus:border-[var(--ios-blue)] focus:ring-2 focus:ring-[var(--ios-blue)]/20"
                {...register("email")}
                disabled={isLoading}
              />
              {errors.email && <p className="text-[13px] text-[var(--ios-red)]">{errors.email.message}</p>}
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label htmlFor="password" className="text-[13px] font-normal text-[var(--label-secondary)]">
                  Password
                </Label>
                <Link
                  href="/forgot-password"
                  className="text-[13px] font-normal text-[var(--ios-blue)] hover:underline"
                >
                  Forgot?
                </Link>
              </div>
              <div className="relative">
                <Input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  placeholder="Enter your password"
                  className="h-11 rounded-[10px] border-[var(--separator)] bg-[var(--fill-tertiary)] pr-10 text-[17px] placeholder:text-[var(--label-tertiary)] focus:border-[var(--ios-blue)] focus:ring-2 focus:ring-[var(--ios-blue)]/20"
                  {...register("password")}
                  disabled={isLoading}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-[var(--label-tertiary)] hover:text-[var(--label-secondary)]"
                  tabIndex={-1}
                >
                  {showPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                </button>
              </div>
              {errors.password && <p className="text-[13px] text-[var(--ios-red)]">{errors.password.message}</p>}
            </div>

            <div className="flex items-center space-x-2">
              <Checkbox
                id="rememberMe"
                checked={rememberMe}
                onCheckedChange={(checked) => setValue("rememberMe", checked as boolean)}
                className="h-5 w-5 rounded-md border-[var(--separator)] data-[state=checked]:bg-[var(--ios-blue)] data-[state=checked]:border-[var(--ios-blue)]"
              />
              <Label
                htmlFor="rememberMe"
                className="text-[15px] font-normal leading-none text-[var(--label-primary)] peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
              >
                Remember me
              </Label>
            </div>

            <Button
              type="submit"
              disabled={isLoading}
              className="h-11 w-full rounded-[10px] bg-[var(--ios-blue)] text-[17px] font-semibold text-white hover:bg-[var(--ios-blue)]/90 active:scale-[0.98] disabled:opacity-50"
            >
              {isLoading ? (
                <>
                  <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                  Signing in...
                </>
              ) : (
                "Sign In"
              )}
            </Button>
          </form>

          <div className="relative">
            <div className="absolute inset-0 flex items-center">
              <span className="w-full border-t border-[var(--separator)]" />
            </div>
            <div className="relative flex justify-center text-xs uppercase">
              <span className="bg-card px-2 text-[13px] text-[var(--label-tertiary)]">Or continue with</span>
            </div>
          </div>

          <OAuthButtons />

          <p className="text-center text-[15px] text-[var(--label-secondary)]">
            Don't have an account?{" "}
            <Link href="/signup" className="font-semibold text-[var(--ios-blue)] hover:underline">
              Sign up
            </Link>
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
