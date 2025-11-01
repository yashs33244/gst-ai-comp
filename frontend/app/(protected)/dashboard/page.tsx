"use client"

import { useAuth } from "@/context/auth-context"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { CheckCircle2, Shield, Mail, Calendar, FileText, ArrowRight, Upload, CheckSquare, TrendingUp } from "lucide-react"
import Link from "next/link"

export default function DashboardPage() {
  const { user } = useAuth()

  const stats = [
    {
      title: "Account Status",
      value: "Active",
      icon: CheckCircle2,
      color: "text-[var(--ios-green)]",
      bgColor: "bg-[var(--ios-green)]/10",
    },
    {
      title: "Email Verified",
      value: user?.emailVerified ? "Yes" : "No",
      icon: Mail,
      color: user?.emailVerified ? "text-[var(--ios-blue)]" : "text-[var(--ios-orange)]",
      bgColor: user?.emailVerified ? "bg-[var(--ios-blue)]/10" : "bg-[var(--ios-orange)]/10",
    },
    {
      title: "Two-Factor Auth",
      value: user?.twoFactorEnabled ? "Enabled" : "Disabled",
      icon: Shield,
      color: user?.twoFactorEnabled ? "text-[var(--ios-green)]" : "text-[var(--label-tertiary)]",
      bgColor: user?.twoFactorEnabled ? "bg-[var(--ios-green)]/10" : "bg-[var(--fill-tertiary)]",
    },
    {
      title: "Member Since",
      value: user?.createdAt ? new Date(user.createdAt).toLocaleDateString() : "N/A",
      icon: Calendar,
      color: "text-[var(--ios-blue)]",
      bgColor: "bg-[var(--ios-blue)]/10",
    },
  ]

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-[34px] font-bold leading-[41px] tracking-[0.37px]">Dashboard</h1>
        <p className="mt-2 text-[17px] text-[var(--label-secondary)]">
          Welcome back, {user?.name || user?.email || "User"}!
        </p>
      </div>

      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat, index) => {
          const Icon = stat.icon
          return (
            <Card key={index} className="border-[var(--separator)] shadow-sm">
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-[13px] font-medium text-[var(--label-secondary)]">{stat.title}</CardTitle>
                <div className={`rounded-full p-2 ${stat.bgColor}`}>
                  <Icon className={`h-4 w-4 ${stat.color}`} />
                </div>
              </CardHeader>
              <CardContent>
                <div className="text-[22px] font-semibold">{stat.value}</div>
              </CardContent>
            </Card>
          )
        })}
      </div>

      {/* GST Compliance Quick Access */}
      <Card className="border-[var(--ios-blue)]/30 bg-gradient-to-br from-[var(--ios-blue)]/5 to-transparent shadow-lg">
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="rounded-full bg-[var(--ios-blue)]/10 p-3">
                <FileText className="h-6 w-6 text-[var(--ios-blue)]" />
              </div>
              <div>
                <CardTitle className="text-[24px] font-bold">GST Compliance</CardTitle>
                <CardDescription className="text-[15px] text-[var(--label-secondary)]">
                  Manage invoices, reconciliation, and filing all in one place
                </CardDescription>
              </div>
            </div>
            <Link href="/gst/dashboard">
              <Button className="bg-[var(--ios-blue)] text-white hover:bg-[var(--ios-blue)]/90">
                Open Dashboard
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
          </div>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-3">
            <div className="flex items-center gap-3 rounded-[10px] bg-white/50 dark:bg-black/20 p-4">
              <div className="rounded-full bg-[var(--ios-green)]/10 p-2">
                <Upload className="h-5 w-5 text-[var(--ios-green)]" />
              </div>
              <div>
                <p className="text-[15px] font-semibold">Upload Invoices</p>
                <p className="text-[13px] text-[var(--label-secondary)]">Photo, CSV, or WhatsApp</p>
              </div>
            </div>
            <div className="flex items-center gap-3 rounded-[10px] bg-white/50 dark:bg-black/20 p-4">
              <div className="rounded-full bg-[var(--ios-orange)]/10 p-2">
                <CheckSquare className="h-5 w-5 text-[var(--ios-orange)]" />
              </div>
              <div>
                <p className="text-[15px] font-semibold">Auto Reconciliation</p>
                <p className="text-[13px] text-[var(--label-secondary)]">Match with GSTR-2A/2B</p>
              </div>
            </div>
            <div className="flex items-center gap-3 rounded-[10px] bg-white/50 dark:bg-black/20 p-4">
              <div className="rounded-full bg-[var(--ios-purple)]/10 p-2">
                <TrendingUp className="h-5 w-5 text-[var(--ios-purple)]" />
              </div>
              <div>
                <p className="text-[15px] font-semibold">GSTR-3B Filing</p>
                <p className="text-[13px] text-[var(--label-secondary)]">One-click export</p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="border-[var(--separator)] shadow-sm">
          <CardHeader>
            <CardTitle className="text-[20px] font-semibold">Account Overview</CardTitle>
            <CardDescription className="text-[15px] text-[var(--label-secondary)]">
              Your account information and status
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between rounded-[10px] bg-[var(--fill-tertiary)] p-4">
              <div>
                <p className="text-[13px] font-medium text-[var(--label-secondary)]">Email Address</p>
                <p className="text-[17px] font-medium">{user?.email}</p>
              </div>
              {user?.emailVerified && <CheckCircle2 className="h-5 w-5 text-[var(--ios-green)]" />}
            </div>

            <div className="flex items-center justify-between rounded-[10px] bg-[var(--fill-tertiary)] p-4">
              <div>
                <p className="text-[13px] font-medium text-[var(--label-secondary)]">User ID</p>
                <p className="text-[15px] font-mono">{user?.id}</p>
              </div>
            </div>

            <div className="flex items-center justify-between rounded-[10px] bg-[var(--fill-tertiary)] p-4">
              <div>
                <p className="text-[13px] font-medium text-[var(--label-secondary)]">Account Created</p>
                <p className="text-[17px] font-medium">
                  {user?.createdAt
                    ? new Date(user.createdAt).toLocaleDateString("en-US", {
                        year: "numeric",
                        month: "long",
                        day: "numeric",
                      })
                    : "N/A"}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="border-[var(--separator)] shadow-sm">
          <CardHeader>
            <CardTitle className="text-[20px] font-semibold">Security Status</CardTitle>
            <CardDescription className="text-[15px] text-[var(--label-secondary)]">
              Keep your account secure
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between rounded-[10px] bg-[var(--fill-tertiary)] p-4">
              <div className="flex items-center gap-3">
                <div
                  className={`rounded-full p-2 ${user?.emailVerified ? "bg-[var(--ios-green)]/10" : "bg-[var(--ios-orange)]/10"}`}
                >
                  <Mail
                    className={`h-4 w-4 ${user?.emailVerified ? "text-[var(--ios-green)]" : "text-[var(--ios-orange)]"}`}
                  />
                </div>
                <div>
                  <p className="text-[15px] font-medium">Email Verification</p>
                  <p className="text-[13px] text-[var(--label-secondary)]">
                    {user?.emailVerified ? "Verified" : "Not verified"}
                  </p>
                </div>
              </div>
            </div>

            <div className="flex items-center justify-between rounded-[10px] bg-[var(--fill-tertiary)] p-4">
              <div className="flex items-center gap-3">
                <div
                  className={`rounded-full p-2 ${user?.twoFactorEnabled ? "bg-[var(--ios-green)]/10" : "bg-[var(--fill-secondary)]"}`}
                >
                  <Shield
                    className={`h-4 w-4 ${user?.twoFactorEnabled ? "text-[var(--ios-green)]" : "text-[var(--label-tertiary)]"}`}
                  />
                </div>
                <div>
                  <p className="text-[15px] font-medium">Two-Factor Authentication</p>
                  <p className="text-[13px] text-[var(--label-secondary)]">
                    {user?.twoFactorEnabled ? "Enabled" : "Not enabled"}
                  </p>
                </div>
              </div>
            </div>

            {!user?.twoFactorEnabled && (
              <div className="rounded-[10px] border border-[var(--ios-orange)]/30 bg-[var(--ios-orange)]/5 p-4">
                <p className="text-[13px] text-[var(--label-secondary)]">
                  Enable two-factor authentication for enhanced security. Visit your settings to set it up.
                </p>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
