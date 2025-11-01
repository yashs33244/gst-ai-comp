"use client"

import { useEffect, useState } from "react"
import { useSearchParams, useRouter } from "next/navigation"
import { Loader2, CheckCircle2, XCircle } from "lucide-react"
import { setTokens } from "@/lib/api"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { useAuth } from "@/context/auth-context"

export default function OAuthCallbackPage() {
  const [status, setStatus] = useState<"loading" | "success" | "error">("loading")
  const [errorMessage, setErrorMessage] = useState("")
  const searchParams = useSearchParams()
  const router = useRouter()
  const { refreshUser } = useAuth()

  useEffect(() => {
    const handleCallback = async () => {
      try {
        const accessToken = searchParams.get("access_token")
        const refreshToken = searchParams.get("refresh_token")
        const error = searchParams.get("error")

        if (error) {
          setStatus("error")
          setErrorMessage(error)
          setTimeout(() => {
            router.push("/login")
          }, 3000)
          return
        }

        if (!accessToken || !refreshToken) {
          setStatus("error")
          setErrorMessage("Missing authentication tokens")
          setTimeout(() => {
            router.push("/login")
          }, 3000)
          return
        }

        // Store tokens
        setTokens(accessToken, refreshToken)

        // Refresh user data
        await refreshUser()

        setStatus("success")
        setTimeout(() => {
          router.push("/dashboard")
        }, 1500)
      } catch (error) {
        console.error("OAuth callback error:", error)
        setStatus("error")
        setErrorMessage("Authentication failed")
        setTimeout(() => {
          router.push("/login")
        }, 3000)
      }
    }

    handleCallback()
  }, [searchParams, router, refreshUser])

  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-4">
      <Card className="w-full max-w-md border-[var(--separator)] shadow-lg">
        <CardHeader className="space-y-2 text-center">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-[var(--fill-tertiary)]">
            {status === "loading" && <Loader2 className="h-8 w-8 animate-spin text-[var(--ios-blue)]" />}
            {status === "success" && <CheckCircle2 className="h-8 w-8 text-[var(--ios-green)]" />}
            {status === "error" && <XCircle className="h-8 w-8 text-[var(--ios-red)]" />}
          </div>
          <CardTitle className="text-[28px] font-semibold leading-[34px] tracking-[0.36px]">
            {status === "loading" && "Authenticating..."}
            {status === "success" && "Success!"}
            {status === "error" && "Authentication Failed"}
          </CardTitle>
          <CardDescription className="text-[15px] leading-[20px] tracking-[-0.24px] text-[var(--label-secondary)]">
            {status === "loading" && "Please wait while we complete your authentication..."}
            {status === "success" && "You've been successfully authenticated. Redirecting to dashboard..."}
            {status === "error" && (errorMessage || "Something went wrong. Redirecting to login...")}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {status === "loading" && (
            <div className="flex justify-center">
              <div className="h-2 w-full overflow-hidden rounded-full bg-[var(--fill-tertiary)]">
                <div className="h-full w-1/2 animate-pulse rounded-full bg-[var(--ios-blue)]" />
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
