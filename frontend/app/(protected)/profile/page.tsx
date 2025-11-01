"use client"

import { useState } from "react"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { Loader2, User, Mail, Phone, FileText } from "lucide-react"
import { useAuth } from "@/context/auth-context"
import { userApi } from "@/lib/api"
import { updateProfileSchema, type UpdateProfileFormData } from "@/lib/validators"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"
import { useToast } from "@/hooks/use-toast"

export default function ProfilePage() {
  const { user, refreshUser } = useAuth()
  const [isLoading, setIsLoading] = useState(false)
  const { toast } = useToast()

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<UpdateProfileFormData>({
    resolver: zodResolver(updateProfileSchema),
    defaultValues: {
      name: user?.name || "",
      bio: "",
      phone: "",
    },
  })

  const onSubmit = async (data: UpdateProfileFormData) => {
    setIsLoading(true)
    try {
      await userApi.updateProfile(data)
      await refreshUser()
      toast({
        title: "Profile updated!",
        description: "Your profile has been successfully updated.",
      })
    } catch (error) {
      console.error("Profile update error:", error)
      toast({
        title: "Update failed",
        description: "Could not update profile. Please try again.",
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const getInitials = (email: string) => {
    return email.substring(0, 2).toUpperCase()
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-[34px] font-bold leading-[41px] tracking-[0.37px]">Profile</h1>
        <p className="mt-2 text-[17px] text-[var(--label-secondary)]">Manage your personal information</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="border-[var(--separator)] shadow-sm lg:col-span-1">
          <CardHeader>
            <CardTitle className="text-[20px] font-semibold">Profile Picture</CardTitle>
            <CardDescription className="text-[15px] text-[var(--label-secondary)]">
              Your avatar and basic info
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col items-center space-y-4">
            <Avatar className="h-32 w-32">
              <AvatarImage src={user?.avatar || "/placeholder.svg"} alt={user?.name || user?.email} />
              <AvatarFallback className="bg-[var(--ios-blue)] text-[32px] text-white">
                {user?.email ? getInitials(user.email) : "U"}
              </AvatarFallback>
            </Avatar>
            <div className="text-center">
              <p className="text-[17px] font-semibold">{user?.name || "User"}</p>
              <p className="text-[15px] text-[var(--label-secondary)]">{user?.email}</p>
            </div>
            <Button
              variant="outline"
              className="h-11 w-full rounded-[10px] border-[var(--separator)] bg-[var(--fill-tertiary)] text-[15px] font-medium hover:bg-[var(--fill-secondary)] active:scale-[0.98]"
            >
              Change Picture
            </Button>
          </CardContent>
        </Card>

        <Card className="border-[var(--separator)] shadow-sm lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-[20px] font-semibold">Personal Information</CardTitle>
            <CardDescription className="text-[15px] text-[var(--label-secondary)]">
              Update your personal details
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
              <div className="space-y-2">
                <Label
                  htmlFor="name"
                  className="flex items-center gap-2 text-[13px] font-normal text-[var(--label-secondary)]"
                >
                  <User className="h-4 w-4" />
                  Full Name
                </Label>
                <Input
                  id="name"
                  type="text"
                  placeholder="Enter your full name"
                  className="h-11 rounded-[10px] border-[var(--separator)] bg-[var(--fill-tertiary)] text-[17px] placeholder:text-[var(--label-tertiary)] focus:border-[var(--ios-blue)] focus:ring-2 focus:ring-[var(--ios-blue)]/20"
                  {...register("name")}
                  disabled={isLoading}
                />
                {errors.name && <p className="text-[13px] text-[var(--ios-red)]">{errors.name.message}</p>}
              </div>

              <div className="space-y-2">
                <Label
                  htmlFor="email"
                  className="flex items-center gap-2 text-[13px] font-normal text-[var(--label-secondary)]"
                >
                  <Mail className="h-4 w-4" />
                  Email Address
                </Label>
                <Input
                  id="email"
                  type="email"
                  value={user?.email || ""}
                  disabled
                  className="h-11 rounded-[10px] border-[var(--separator)] bg-[var(--fill-tertiary)] text-[17px] opacity-60"
                />
                <p className="text-[13px] text-[var(--label-tertiary)]">
                  Email cannot be changed here. Go to Settings to update your email.
                </p>
              </div>

              <div className="space-y-2">
                <Label
                  htmlFor="phone"
                  className="flex items-center gap-2 text-[13px] font-normal text-[var(--label-secondary)]"
                >
                  <Phone className="h-4 w-4" />
                  Phone Number
                </Label>
                <Input
                  id="phone"
                  type="tel"
                  placeholder="+1 (555) 000-0000"
                  className="h-11 rounded-[10px] border-[var(--separator)] bg-[var(--fill-tertiary)] text-[17px] placeholder:text-[var(--label-tertiary)] focus:border-[var(--ios-blue)] focus:ring-2 focus:ring-[var(--ios-blue)]/20"
                  {...register("phone")}
                  disabled={isLoading}
                />
                {errors.phone && <p className="text-[13px] text-[var(--ios-red)]">{errors.phone.message}</p>}
              </div>

              <div className="space-y-2">
                <Label
                  htmlFor="bio"
                  className="flex items-center gap-2 text-[13px] font-normal text-[var(--label-secondary)]"
                >
                  <FileText className="h-4 w-4" />
                  Bio
                </Label>
                <Textarea
                  id="bio"
                  placeholder="Tell us about yourself..."
                  rows={4}
                  className="rounded-[10px] border-[var(--separator)] bg-[var(--fill-tertiary)] text-[17px] placeholder:text-[var(--label-tertiary)] focus:border-[var(--ios-blue)] focus:ring-2 focus:ring-[var(--ios-blue)]/20"
                  {...register("bio")}
                  disabled={isLoading}
                />
                {errors.bio && <p className="text-[13px] text-[var(--ios-red)]">{errors.bio.message}</p>}
              </div>

              <Button
                type="submit"
                disabled={isLoading}
                className="h-11 w-full rounded-[10px] bg-[var(--ios-blue)] text-[17px] font-semibold text-white hover:bg-[var(--ios-blue)]/90 active:scale-[0.98] disabled:opacity-50"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                    Saving...
                  </>
                ) : (
                  "Save Changes"
                )}
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
