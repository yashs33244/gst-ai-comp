"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import { Loader2, Shield } from "lucide-react"
import { authApi } from "@/lib/api"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { useToast } from "@/hooks/use-toast"
import { useAuth } from "@/context/auth-context"

export default function TwoFactorVerifyPage() {
  const [verificationCode, setVerificationCode] = useState("")
  const [isVerifying, setIsVerifying] = useState(false)
  const [useRecoveryCode, setUseRecoveryCode] = useState(false)
  const router = useRouter()
  const { toast } = useToast()
  const { refreshUser } = useAuth()

  const handleVerify = async () => {
    const codeLength = useRecoveryCode ? 8 : 6
    if (verificationCode.length !== codeLength) {
      toast({
        title: "Invalid code",
        description: `Please enter a ${codeLength}-${useRecoveryCode ? "character" : "digit"} code.`,
        variant: "destructive",
      })
      return
    }

    setIsVerifying(true)
    try {
      await authApi.verify2FA(verificationCode, true)
      await refreshUser()
      toast({
        title: "Verified!",
        description: "Two-factor authentication successful.",
      })
      router.push("/dashboard")
    } catch (error) {
      console.error("2FA verification error:", error)
      toast({
        title: "Verification failed",
        description: "Invalid code. Please try again.",
        variant: "destructive",
      })
      setVerificationCode("")
    } finally {
      setIsVerifying(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-4">
      <Card className="w-full max-w-md border-[var(--separator)] shadow-lg">
        <CardHeader className="space-y-2 text-center">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-[var(--fill-tertiary)]">
            <Shield className="h-8 w-8 text-[var(--ios-blue)]" />
          </div>
          <CardTitle className="text-[28px] font-semibold leading-[34px] tracking-[0.36px]">
            Two-Factor Authentication
          </CardTitle>
          <CardDescription className="text-[15px] leading-[20px] tracking-[-0.24px] text-[var(--label-secondary)]">
            {useRecoveryCode ? "Enter one of your recovery codes" : "Enter the code from your authenticator app"}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="space-y-3">
            <input
              type="text"
              inputMode={useRecoveryCode ? "text" : "numeric"}
              maxLength={useRecoveryCode ? 8 : 6}
              value={verificationCode}
              onChange={(e) => {
                const value = useRecoveryCode ? e.target.value : e.target.value.replace(/\D/g, "")
                setVerificationCode(value)
              }}
              placeholder={useRecoveryCode ? "XXXXXXXX" : "000000"}
              className="h-14 w-full rounded-[10px] border border-[var(--separator)] bg-[var(--fill-tertiary)] text-center text-[24px] font-semibold tracking-[0.5em] placeholder:text-[var(--label-tertiary)] focus:border-[var(--ios-blue)] focus:outline-none focus:ring-2 focus:ring-[var(--ios-blue)]/20"
            />

            <Button
              onClick={handleVerify}
              disabled={isVerifying || verificationCode.length < (useRecoveryCode ? 8 : 6)}
              className="h-11 w-full rounded-[10px] bg-[var(--ios-blue)] text-[17px] font-semibold text-white hover:bg-[var(--ios-blue)]/90 active:scale-[0.98] disabled:opacity-50"
            >
              {isVerifying ? (
                <>
                  <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                  Verifying...
                </>
              ) : (
                "Verify"
              )}
            </Button>
          </div>

          <div className="relative">
            <div className="absolute inset-0 flex items-center">
              <span className="w-full border-t border-[var(--separator)]" />
            </div>
            <div className="relative flex justify-center text-xs uppercase">
              <span className="bg-card px-2 text-[13px] text-[var(--label-tertiary)]">Or</span>
            </div>
          </div>

          <Button
            type="button"
            variant="outline"
            onClick={() => {
              setUseRecoveryCode(!useRecoveryCode)
              setVerificationCode("")
            }}
            className="h-11 w-full rounded-[10px] border-[var(--separator)] bg-[var(--fill-tertiary)] text-[15px] font-medium hover:bg-[var(--fill-secondary)] active:scale-[0.98]"
          >
            {useRecoveryCode ? "Use Authenticator Code" : "Use Recovery Code"}
          </Button>

          <div className="text-center">
            <Button
              type="button"
              variant="ghost"
              onClick={() => router.push("/login")}
              className="text-[15px] font-semibold text-[var(--ios-blue)] hover:underline"
            >
              Back to Login
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
