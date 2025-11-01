"use client"

import { useState } from "react"
import Link from "next/link"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { Eye, EyeOff, Loader2, Check, X } from "lucide-react"
import { useAuth } from "@/context/auth-context"
import { signupSchema, type SignupFormData } from "@/lib/validators"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Checkbox } from "@/components/ui/checkbox"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { OAuthButtons } from "@/components/auth/oauth-buttons"

export default function SignupPage() {
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const { signup } = useAuth()

  const {
    register,
    handleSubmit,
    formState: { errors },
    watch,
    setValue,
  } = useForm<SignupFormData>({
    resolver: zodResolver(signupSchema),
    defaultValues: {
      acceptTerms: false,
    },
  })

  const password = watch("password")
  const acceptTerms = watch("acceptTerms")

  const passwordRequirements = [
    { label: "At least 8 characters", met: password?.length >= 8 },
    { label: "One uppercase letter", met: /[A-Z]/.test(password || "") },
    { label: "One lowercase letter", met: /[a-z]/.test(password || "") },
    { label: "One number", met: /[0-9]/.test(password || "") },
  ]

  const onSubmit = async (data: SignupFormData) => {
    setIsLoading(true)
    try {
      await signup(data)
    } catch (error) {
      console.error("Signup error:", error)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-4">
      <Card className="w-full max-w-md border-[var(--separator)] shadow-lg">
        <CardHeader className="space-y-2 text-center">
          <CardTitle className="text-[28px] font-semibold leading-[34px] tracking-[0.36px]">Create Account</CardTitle>
          <CardDescription className="text-[15px] leading-[20px] tracking-[-0.24px] text-[var(--label-secondary)]">
            Sign up to get started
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
              <Label htmlFor="password" className="text-[13px] font-normal text-[var(--label-secondary)]">
                Password
              </Label>
              <div className="relative">
                <Input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  placeholder="Create a password"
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

              {password && (
                <div className="space-y-2 rounded-[10px] bg-[var(--fill-tertiary)] p-3">
                  <p className="text-[13px] font-medium text-[var(--label-secondary)]">Password requirements:</p>
                  <ul className="space-y-1">
                    {passwordRequirements.map((req, index) => (
                      <li key={index} className="flex items-center gap-2 text-[13px]">
                        {req.met ? (
                          <Check className="h-4 w-4 text-[var(--ios-green)]" />
                        ) : (
                          <X className="h-4 w-4 text-[var(--label-tertiary)]" />
                        )}
                        <span className={req.met ? "text-[var(--ios-green)]" : "text-[var(--label-tertiary)]"}>
                          {req.label}
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="passwordConfirmation" className="text-[13px] font-normal text-[var(--label-secondary)]">
                Confirm Password
              </Label>
              <div className="relative">
                <Input
                  id="passwordConfirmation"
                  type={showConfirmPassword ? "text" : "password"}
                  placeholder="Confirm your password"
                  className="h-11 rounded-[10px] border-[var(--separator)] bg-[var(--fill-tertiary)] pr-10 text-[17px] placeholder:text-[var(--label-tertiary)] focus:border-[var(--ios-blue)] focus:ring-2 focus:ring-[var(--ios-blue)]/20"
                  {...register("passwordConfirmation")}
                  disabled={isLoading}
                />
                <button
                  type="button"
                  onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-[var(--label-tertiary)] hover:text-[var(--label-secondary)]"
                  tabIndex={-1}
                >
                  {showConfirmPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                </button>
              </div>
              {errors.passwordConfirmation && (
                <p className="text-[13px] text-[var(--ios-red)]">{errors.passwordConfirmation.message}</p>
              )}
            </div>

            <div className="flex items-start space-x-2">
              <Checkbox
                id="acceptTerms"
                checked={acceptTerms}
                onCheckedChange={(checked) => setValue("acceptTerms", checked as boolean)}
                className="mt-0.5 h-5 w-5 rounded-md border-[var(--separator)] data-[state=checked]:bg-[var(--ios-blue)] data-[state=checked]:border-[var(--ios-blue)]"
              />
              <Label
                htmlFor="acceptTerms"
                className="text-[15px] font-normal leading-tight text-[var(--label-primary)] peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
              >
                I agree to the{" "}
                <Link href="/terms" className="text-[var(--ios-blue)] hover:underline">
                  Terms of Service
                </Link>{" "}
                and{" "}
                <Link href="/privacy" className="text-[var(--ios-blue)] hover:underline">
                  Privacy Policy
                </Link>
              </Label>
            </div>
            {errors.acceptTerms && <p className="text-[13px] text-[var(--ios-red)]">{errors.acceptTerms.message}</p>}

            <Button
              type="submit"
              disabled={isLoading}
              className="h-11 w-full rounded-[10px] bg-[var(--ios-blue)] text-[17px] font-semibold text-white hover:bg-[var(--ios-blue)]/90 active:scale-[0.98] disabled:opacity-50"
            >
              {isLoading ? (
                <>
                  <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                  Creating account...
                </>
              ) : (
                "Create Account"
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
            Already have an account?{" "}
            <Link href="/login" className="font-semibold text-[var(--ios-blue)] hover:underline">
              Sign in
            </Link>
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
