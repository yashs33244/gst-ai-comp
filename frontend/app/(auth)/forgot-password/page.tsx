"use client"

import { useState } from "react"
import Link from "next/link"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { Loader2, Mail, CheckCircle2 } from "lucide-react"
import { authApi } from "@/lib/api"
import { forgotPasswordSchema, type ForgotPasswordFormData } from "@/lib/validators"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { useToast } from "@/hooks/use-toast"

export default function ForgotPasswordPage() {
  const [isLoading, setIsLoading] = useState(false)
  const [isSuccess, setIsSuccess] = useState(false)
  const { toast } = useToast()

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ForgotPasswordFormData>({
    resolver: zodResolver(forgotPasswordSchema),
  })

  const onSubmit = async (data: ForgotPasswordFormData) => {
    setIsLoading(true)
    try {
      await authApi.forgotPassword(data)
      setIsSuccess(true)
      toast({
        title: "Email sent!",
        description: "Check your inbox for password reset instructions.",
      })
    } catch (error) {
      console.error("Forgot password error:", error)
      toast({
        title: "Request failed",
        description: "Could not send reset email. Please try again.",
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  if (isSuccess) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-background p-4">
        <Card className="w-full max-w-md border-[var(--separator)] shadow-lg">
          <CardHeader className="space-y-2 text-center">
            <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-[var(--fill-tertiary)]">
              <CheckCircle2 className="h-8 w-8 text-[var(--ios-green)]" />
            </div>
            <CardTitle className="text-[28px] font-semibold leading-[34px] tracking-[0.36px]">
              Check Your Email
            </CardTitle>
            <CardDescription className="text-[15px] leading-[20px] tracking-[-0.24px] text-[var(--label-secondary)]">
              We've sent password reset instructions to your email address. Please check your inbox and follow the link
              to reset your password.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="rounded-[10px] bg-[var(--fill-tertiary)] p-4">
              <p className="text-[13px] text-[var(--label-secondary)]">
                Didn't receive the email? Check your spam folder or try again in a few minutes.
              </p>
            </div>
            <Link href="/login">
              <Button className="h-11 w-full rounded-[10px] bg-[var(--ios-blue)] text-[17px] font-semibold text-white hover:bg-[var(--ios-blue)]/90 active:scale-[0.98]">
                Back to Login
              </Button>
            </Link>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-4">
      <Card className="w-full max-w-md border-[var(--separator)] shadow-lg">
        <CardHeader className="space-y-2 text-center">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-[var(--fill-tertiary)]">
            <Mail className="h-8 w-8 text-[var(--ios-blue)]" />
          </div>
          <CardTitle className="text-[28px] font-semibold leading-[34px] tracking-[0.36px]">Forgot Password?</CardTitle>
          <CardDescription className="text-[15px] leading-[20px] tracking-[-0.24px] text-[var(--label-secondary)]">
            Enter your email address and we'll send you instructions to reset your password.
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

            <Button
              type="submit"
              disabled={isLoading}
              className="h-11 w-full rounded-[10px] bg-[var(--ios-blue)] text-[17px] font-semibold text-white hover:bg-[var(--ios-blue)]/90 active:scale-[0.98] disabled:opacity-50"
            >
              {isLoading ? (
                <>
                  <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                  Sending...
                </>
              ) : (
                "Send Reset Link"
              )}
            </Button>
          </form>

          <div className="text-center">
            <Link href="/login" className="text-[15px] font-semibold text-[var(--ios-blue)] hover:underline">
              Back to Login
            </Link>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
