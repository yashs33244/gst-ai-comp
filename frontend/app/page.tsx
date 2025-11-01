import Link from "next/link"
import { ArrowRight, Shield, Smartphone, Zap, Lock, CheckCircle2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-[var(--separator)] bg-background/80 backdrop-blur-xl sticky top-0 z-50">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex h-16 items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="h-8 w-8 rounded-xl bg-gradient-to-br from-[var(--ios-blue)] to-blue-600 flex items-center justify-center">
                <Lock className="h-5 w-5 text-white" />
              </div>
              <span className="text-xl font-semibold text-[var(--label-primary)]">SecureAuth</span>
            </div>
            <nav className="flex items-center gap-3">
              <Link href="/login">
                <Button variant="ghost" className="text-[var(--label-primary)] hover:bg-[var(--fill-secondary)]">
                  Sign In
                </Button>
              </Link>
              <Link href="/signup">
                <Button className="bg-[var(--ios-blue)] hover:bg-[var(--ios-blue)]/90 text-white rounded-xl">
                  Get Started
                </Button>
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="container mx-auto px-4 sm:px-6 lg:px-8 pt-20 pb-16">
        <div className="max-w-4xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[var(--fill-secondary)] text-[var(--label-secondary)] text-sm mb-6">
            <Shield className="h-4 w-4 text-[var(--ios-blue)]" />
            Enterprise-grade security
          </div>
          <h1 className="text-5xl sm:text-6xl lg:text-7xl font-bold text-[var(--label-primary)] mb-6 leading-tight text-balance">
            Authentication
            <br />
            <span className="text-[var(--ios-blue)]">Made Simple</span>
          </h1>
          <p className="text-xl text-[var(--label-secondary)] mb-10 max-w-2xl mx-auto leading-relaxed text-pretty">
            Secure, modern authentication with 2FA, OAuth, and seamless user experience. Built with Apple's design
            principles.
          </p>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <Link href="/signup">
              <Button
                size="lg"
                className="bg-[var(--ios-blue)] hover:bg-[var(--ios-blue)]/90 text-white rounded-xl h-14 px-8 text-lg group"
              >
                Start Free Trial
                <ArrowRight className="ml-2 h-5 w-5 group-hover:translate-x-1 transition-transform" />
              </Button>
            </Link>
            <Link href="/login">
              <Button
                size="lg"
                variant="outline"
                className="border-[var(--separator)] text-[var(--label-primary)] hover:bg-[var(--fill-secondary)] rounded-xl h-14 px-8 text-lg bg-transparent"
              >
                View Demo
              </Button>
            </Link>
          </div>

          {/* Admin Credentials Card */}
          <Card className="mt-12 p-6 bg-[var(--fill-tertiary)] border-[var(--separator)] max-w-md mx-auto">
            <div className="flex items-start gap-3">
              <div className="h-10 w-10 rounded-lg bg-[var(--ios-blue)]/10 flex items-center justify-center flex-shrink-0">
                <Lock className="h-5 w-5 text-[var(--ios-blue)]" />
              </div>
              <div className="text-left">
                <h3 className="font-semibold text-[var(--label-primary)] mb-2">Demo Credentials</h3>
                <div className="space-y-1 text-sm text-[var(--label-secondary)]">
                  <p>
                    <span className="font-medium text-[var(--label-primary)]">Email:</span> admin@example.com
                  </p>
                  <p>
                    <span className="font-medium text-[var(--label-primary)]">Password:</span> Admin123!
                  </p>
                </div>
              </div>
            </div>
          </Card>
        </div>
      </section>

      {/* Features Section */}
      <section className="container mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-[var(--label-primary)] mb-4">Everything you need</h2>
            <p className="text-lg text-[var(--label-secondary)] max-w-2xl mx-auto">
              Built with security, performance, and user experience in mind
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, index) => (
              <Card
                key={index}
                className="p-6 bg-card border-[var(--separator)] hover:border-[var(--ios-blue)]/50 transition-all duration-300 hover:shadow-lg hover:shadow-[var(--ios-blue)]/10"
              >
                <div className="h-12 w-12 rounded-xl bg-gradient-to-br from-[var(--ios-blue)] to-blue-600 flex items-center justify-center mb-4">
                  <feature.icon className="h-6 w-6 text-white" />
                </div>
                <h3 className="text-xl font-semibold text-[var(--label-primary)] mb-2">{feature.title}</h3>
                <p className="text-[var(--label-secondary)] leading-relaxed">{feature.description}</p>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="container mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <Card className="max-w-4xl mx-auto p-12 bg-gradient-to-br from-[var(--ios-blue)] to-blue-600 border-0 text-center">
          <h2 className="text-4xl font-bold text-white mb-4">Ready to get started?</h2>
          <p className="text-xl text-white/90 mb-8 max-w-2xl mx-auto">
            Join thousands of users who trust our authentication platform
          </p>
          <Link href="/signup">
            <Button
              size="lg"
              className="bg-white text-[var(--ios-blue)] hover:bg-white/90 rounded-xl h-14 px-8 text-lg font-semibold"
            >
              Create Your Account
            </Button>
          </Link>
        </Card>
      </section>

      {/* Footer */}
      <footer className="border-t border-[var(--separator)] py-12">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <div className="flex items-center gap-2">
              <div className="h-8 w-8 rounded-xl bg-gradient-to-br from-[var(--ios-blue)] to-blue-600 flex items-center justify-center">
                <Lock className="h-5 w-5 text-white" />
              </div>
              <span className="text-lg font-semibold text-[var(--label-primary)]">SecureAuth</span>
            </div>
            <p className="text-sm text-[var(--label-secondary)]">© 2025 SecureAuth. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  )
}

const features = [
  {
    icon: Shield,
    title: "Two-Factor Authentication",
    description: "Add an extra layer of security with TOTP-based 2FA. Keep your account safe from unauthorized access.",
  },
  {
    icon: Smartphone,
    title: "OAuth Integration",
    description: "Sign in with Google, GitHub, Apple, or Microsoft. One-click authentication for your convenience.",
  },
  {
    icon: Zap,
    title: "Lightning Fast",
    description: "Optimized performance with automatic token refresh and seamless session management.",
  },
  {
    icon: Lock,
    title: "Secure by Default",
    description: "Industry-standard encryption, secure cookie storage, and automatic CSRF protection.",
  },
  {
    icon: CheckCircle2,
    title: "Email Verification",
    description: "Verify user emails automatically with secure token-based verification system.",
  },
  {
    icon: Shield,
    title: "Password Recovery",
    description: "Easy and secure password reset flow with time-limited tokens and email notifications.",
  },
]
