"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { Loader2, Shield, Download, Copy, CheckCircle2 } from "lucide-react"
import { authApi } from "@/lib/api"
import type { TwoFactorSetup } from "@/types/auth"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { useToast } from "@/hooks/use-toast"
import { useAuth } from "@/context/auth-context"
import Image from "next/image"

export default function TwoFactorSetupPage() {
  const [setup, setSetup] = useState<TwoFactorSetup | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [verificationCode, setVerificationCode] = useState("")
  const [isVerifying, setIsVerifying] = useState(false)
  const [copiedCode, setCopiedCode] = useState(false)
  const router = useRouter()
  const { toast } = useToast()
  const { refreshUser } = useAuth()

  useEffect(() => {
    const initSetup = async () => {
      try {
        const data = await authApi.setup2FA()
        setSetup(data)
      } catch (error) {
        console.error("2FA setup error:", error)
        toast({
          title: "Setup failed",
          description: "Could not initialize 2FA setup. Please try again.",
          variant: "destructive",
        })
        router.push("/settings")
      } finally {
        setIsLoading(false)
      }
    }

    initSetup()
  }, [router, toast])

  const handleCopySecret = () => {
    if (setup?.secret) {
      navigator.clipboard.writeText(setup.secret)
      setCopiedCode(true)
      toast({
        title: "Copied!",
        description: "Secret key copied to clipboard.",
      })
      setTimeout(() => setCopiedCode(false), 2000)
    }
  }

  const handleDownloadRecoveryCodes = () => {
    if (setup?.recoveryCodes) {
      const content = `Two-Factor Authentication Recovery Codes\n\nSave these codes in a secure location. Each code can only be used once.\n\n${setup.recoveryCodes.join("\n")}\n\nGenerated: ${new Date().toLocaleString()}`
      const blob = new Blob([content], { type: "text/plain" })
      const url = URL.createObjectURL(blob)
      const a = document.createElement("a")
      a.href = url
      a.download = "2fa-recovery-codes.txt"
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      URL.revokeObjectURL(url)
      toast({
        title: "Downloaded!",
        description: "Recovery codes saved to your device.",
      })
    }
  }

  const handleVerify = async () => {
    if (verificationCode.length !== 6) {
      toast({
        title: "Invalid code",
        description: "Please enter a 6-digit code.",
        variant: "destructive",
      })
      return
    }

    setIsVerifying(true)
    try {
      await authApi.verify2FA(verificationCode)
      await refreshUser()
      toast({
        title: "2FA enabled!",
        description: "Two-factor authentication has been successfully enabled.",
      })
      router.push("/settings")
    } catch (error) {
      console.error("2FA verification error:", error)
      toast({
        title: "Verification failed",
        description: "Invalid code. Please try again.",
        variant: "destructive",
      })
    } finally {
      setIsVerifying(false)
    }
  }

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-background">
        <Loader2 className="h-8 w-8 animate-spin text-[var(--ios-blue)]" />
      </div>
    )
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-4">
      <Card className="w-full max-w-2xl border-[var(--separator)] shadow-lg">
        <CardHeader className="space-y-2 text-center">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-[var(--fill-tertiary)]">
            <Shield className="h-8 w-8 text-[var(--ios-blue)]" />
          </div>
          <CardTitle className="text-[28px] font-semibold leading-[34px] tracking-[0.36px]">
            Enable Two-Factor Authentication
          </CardTitle>
          <CardDescription className="text-[15px] leading-[20px] tracking-[-0.24px] text-[var(--label-secondary)]">
            Add an extra layer of security to your account
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Step 1: Scan QR Code */}
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <div className="flex h-6 w-6 items-center justify-center rounded-full bg-[var(--ios-blue)] text-[13px] font-semibold text-white">
                1
              </div>
              <h3 className="text-[17px] font-semibold">Scan QR Code</h3>
            </div>
            <p className="text-[15px] text-[var(--label-secondary)]">
              Use an authenticator app like Google Authenticator, Authy, or 1Password to scan this QR code.
            </p>
            {setup?.qrCode && (
              <div className="flex justify-center rounded-[12px] bg-white p-6">
                <Image
                  src={setup.qrCode || "/placeholder.svg"}
                  alt="2FA QR Code"
                  width={200}
                  height={200}
                  className="rounded-lg"
                />
              </div>
            )}
          </div>

          {/* Step 2: Manual Entry */}
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <div className="flex h-6 w-6 items-center justify-center rounded-full bg-[var(--ios-blue)] text-[13px] font-semibold text-white">
                2
              </div>
              <h3 className="text-[17px] font-semibold">Or Enter Manually</h3>
            </div>
            <p className="text-[15px] text-[var(--label-secondary)]">
              If you can't scan the QR code, enter this secret key manually:
            </p>
            <div className="flex items-center gap-2 rounded-[10px] bg-[var(--fill-tertiary)] p-4">
              <code className="flex-1 break-all text-[15px] font-mono">{setup?.secret}</code>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                onClick={handleCopySecret}
                className="h-8 w-8 rounded-md p-0 hover:bg-[var(--fill-secondary)]"
              >
                {copiedCode ? (
                  <CheckCircle2 className="h-4 w-4 text-[var(--ios-green)]" />
                ) : (
                  <Copy className="h-4 w-4" />
                )}
              </Button>
            </div>
          </div>

          {/* Step 3: Save Recovery Codes */}
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <div className="flex h-6 w-6 items-center justify-center rounded-full bg-[var(--ios-blue)] text-[13px] font-semibold text-white">
                3
              </div>
              <h3 className="text-[17px] font-semibold">Save Recovery Codes</h3>
            </div>
            <p className="text-[15px] text-[var(--label-secondary)]">
              Save these recovery codes in a secure location. You can use them to access your account if you lose your
              device.
            </p>
            <div className="rounded-[10px] bg-[var(--fill-tertiary)] p-4">
              <div className="grid grid-cols-2 gap-2">
                {setup?.recoveryCodes.map((code, index) => (
                  <code key={index} className="text-[13px] font-mono">
                    {code}
                  </code>
                ))}
              </div>
            </div>
            <Button
              type="button"
              variant="outline"
              onClick={handleDownloadRecoveryCodes}
              className="h-11 w-full rounded-[10px] border-[var(--separator)] bg-[var(--fill-tertiary)] text-[15px] font-medium hover:bg-[var(--fill-secondary)] active:scale-[0.98]"
            >
              <Download className="mr-2 h-5 w-5" />
              Download Recovery Codes
            </Button>
          </div>

          {/* Step 4: Verify */}
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <div className="flex h-6 w-6 items-center justify-center rounded-full bg-[var(--ios-blue)] text-[13px] font-semibold text-white">
                4
              </div>
              <h3 className="text-[17px] font-semibold">Verify Setup</h3>
            </div>
            <p className="text-[15px] text-[var(--label-secondary)]">
              Enter the 6-digit code from your authenticator app to complete setup.
            </p>
            <input
              type="text"
              inputMode="numeric"
              maxLength={6}
              value={verificationCode}
              onChange={(e) => setVerificationCode(e.target.value.replace(/\D/g, ""))}
              placeholder="000000"
              className="h-14 w-full rounded-[10px] border border-[var(--separator)] bg-[var(--fill-tertiary)] text-center text-[24px] font-semibold tracking-[0.5em] placeholder:text-[var(--label-tertiary)] focus:border-[var(--ios-blue)] focus:outline-none focus:ring-2 focus:ring-[var(--ios-blue)]/20"
            />
            <Button
              onClick={handleVerify}
              disabled={isVerifying || verificationCode.length !== 6}
              className="h-11 w-full rounded-[10px] bg-[var(--ios-blue)] text-[17px] font-semibold text-white hover:bg-[var(--ios-blue)]/90 active:scale-[0.98] disabled:opacity-50"
            >
              {isVerifying ? (
                <>
                  <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                  Verifying...
                </>
              ) : (
                "Enable 2FA"
              )}
            </Button>
          </div>

          <div className="text-center">
            <Button
              type="button"
              variant="ghost"
              onClick={() => router.push("/settings")}
              className="text-[15px] font-semibold text-[var(--ios-blue)] hover:underline"
            >
              Cancel
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
