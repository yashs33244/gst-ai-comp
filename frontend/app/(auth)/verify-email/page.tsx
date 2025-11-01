"use client"

import { useEffect, useState } from "react"
import { useSearchParams, useRouter } from "next/navigation"
import Link from "next/link"
import { CheckCircle2, XCircle, Loader2, Mail } from "lucide-react"
import { authApi } from "@/lib/api"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { useToast } from "@/hooks/use-toast"

export default function VerifyEmailPage() {
  const [status, setStatus] = useState<"loading" | "success" | "error" | "pending">("pending")
  const [isResending, setIsResending] = useState(false)
  const searchParams = useSearchParams()
  const router = useRouter()
  const { toast } = useToast()
  const token = searchParams.get("token")

  useEffect(() => {
    if (token) {
      verifyEmail(token)
    }
  }, [token])

  const verifyEmail = async (verificationToken: string) => {
    setStatus("loading")
    try {
      await authApi.verifyEmail(verificationToken)
      setStatus("success")
      toast({
        title: "Email verified!",
        description: "Your email has been successfully verified.",
      })
      setTimeout(() => {
        router.push("/dashboard")
      }, 2000)
    } catch (error) {
      console.error("Verification error:", error)
      setStatus("error")
      toast({
        title: "Verification failed",
        description: "The verification link is invalid or has expired.",
        variant: "destructive",
      })
    }
  }

  const handleResendVerification = async () => {
    setIsResending(true)
    try {
      await authApi.resendVerification()
      toast({
        title: "Email sent!",
        description: "A new verification email has been sent to your inbox.",
      })
    } catch (error) {
      console.error("Resend error:", error)
      toast({
        title: "Failed to resend",
        description: "Could not send verification email. Please try again.",
        variant: "destructive",
      })
    } finally {
      setIsResending(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-4">
      <Card className="w-full max-w-md border-[var(--separator)] shadow-lg">
        <CardHeader className="space-y-2 text-center">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-[var(--fill-tertiary)]">
            {status === "loading" && <Loader2 className="h-8 w-8 animate-spin text-[var(--ios-blue)]" />}
            {status === "success" && <CheckCircle2 className="h-8 w-8 text-[var(--ios-green)]" />}
            {status === "error" && <XCircle className="h-8 w-8 text-[var(--ios-red)]" />}
            {status === "pending" && <Mail className="h-8 w-8 text-[var(--ios-blue)]" />}
          </div>
          <CardTitle className="text-[28px] font-semibold leading-[34px] tracking-[0.36px]">
            {status === "loading" && "Verifying Email"}
            {status === "success" && "Email Verified!"}
            {status === "error" && "Verification Failed"}
            {status === "pending" && "Check Your Email"}
          </CardTitle>
          <CardDescription className="text-[15px] leading-[20px] tracking-[-0.24px] text-[var(--label-secondary)]">
            {status === "loading" && "Please wait while we verify your email address..."}
            {status === "success" && "Your email has been successfully verified. Redirecting to dashboard..."}
            {status === "error" && "The verification link is invalid or has expired."}
            {status === "pending" &&
              "We've sent a verification link to your email address. Please check your inbox and click the link to verify your account."}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {status === "error" && (
            <Button
              onClick={handleResendVerification}
              disabled={isResending}
              className="h-11 w-full rounded-[10px] bg-[var(--ios-blue)] text-[17px] font-semibold text-white hover:bg-[var(--ios-blue)]/90 active:scale-[0.98] disabled:opacity-50"
            >
              {isResending ? (
                <>
                  <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                  Sending...
                </>
              ) : (
                "Resend Verification Email"
              )}
            </Button>
          )}

          {status === "pending" && (
            <Button
              onClick={handleResendVerification}
              disabled={isResending}
              variant="outline"
              className="h-11 w-full rounded-[10px] border-[var(--separator)] bg-[var(--fill-tertiary)] text-[15px] font-medium hover:bg-[var(--fill-secondary)] active:scale-[0.98]"
            >
              {isResending ? (
                <>
                  <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                  Sending...
                </>
              ) : (
                "Resend Email"
              )}
            </Button>
          )}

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
