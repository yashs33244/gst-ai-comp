"use client"

import { useEffect } from "react"
import { useRouter, useSearchParams } from "next/navigation"
import { useToast } from "@/hooks/use-toast"
import { setTokens } from "@/lib/api"
import { useAuth } from "@/context/auth-context"
import { Loader2 } from "lucide-react"

export default function AuthCallbackPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const { toast } = useToast()
  const { refreshUser } = useAuth()

  useEffect(() => {
    const handleCallback = async () => {
      try {
        const error = searchParams.get('error')
        const accessToken = searchParams.get('access_token')
        const refreshToken = searchParams.get('refresh_token')
        const userId = searchParams.get('user_id')

        if (error) {
          console.error('OAuth error:', error)
          toast({
            title: "Authentication failed",
            description: decodeURIComponent(error),
            variant: "destructive",
          })
          
          // Redirect to login after a short delay
          setTimeout(() => router.push('/login'), 2000)
          return
        }

        if (!accessToken || !refreshToken) {
          console.error('Missing tokens:', { accessToken: !!accessToken, refreshToken: !!refreshToken })
          toast({
            title: "Authentication failed",
            description: "Missing authentication tokens. Please try again.",
            variant: "destructive",
          })
          
          // Redirect to login after a short delay
          setTimeout(() => router.push('/login'), 2000)
          return
        }

        console.log('Storing tokens and refreshing user...')
        // Store tokens
        setTokens(accessToken, refreshToken)
        
        // Refresh user data from the backend
        await refreshUser()
        
        toast({
          title: "Welcome!",
          description: "You have been successfully authenticated.",
        })

        // Redirect to dashboard
        console.log('Redirecting to dashboard...')
        router.push('/dashboard')

      } catch (error) {
        console.error('OAuth callback error:', error)
        
        toast({
          title: "Authentication failed",
          description: error instanceof Error ? error.message : "An unexpected error occurred. Please try again.",
          variant: "destructive",
        })
        
        // Redirect to login after a short delay
        setTimeout(() => router.push('/login'), 2000)
      }
    }

    handleCallback()
  }, [searchParams, router, toast, refreshUser])

  return (
    <div className="min-h-screen flex items-center justify-center bg-background p-4">
      <div className="max-w-md w-full space-y-8 text-center">
        <div className="space-y-4">
          <Loader2 className="h-12 w-12 animate-spin mx-auto text-[var(--ios-blue)]" />
          <h2 className="text-2xl font-semibold text-[var(--label-primary)]">
            Completing authentication...
          </h2>
          <p className="text-[var(--label-secondary)]">
            Please wait while we process your login.
          </p>
        </div>
      </div>
    </div>
  )
}
