"use client"

import { useState, useEffect } from "react"
import { gstApi, Organization } from "@/lib/gst-api"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Plus, Building2, ArrowRight } from "lucide-react"
import Link from "next/link"
import { useToast } from "@/hooks/use-toast"

export default function OrganizationsPage() {
  const { toast } = useToast()
  const [organizations, setOrganizations] = useState<Organization[]>([])
  const [loading, setLoading] = useState(true)
  const [isDialogOpen, setIsDialogOpen] = useState(false)
  const [creating, setCreating] = useState(false)
  
  const [formData, setFormData] = useState({
    gstin: "",
    business_name: "",
    state_code: "",
  })

  useEffect(() => {
    loadOrganizations()
  }, [])

  const loadOrganizations = async () => {
    try {
      setLoading(true)
      const data = await gstApi.getOrganizations()
      setOrganizations(data)
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to load organizations",
        variant: "destructive",
      })
    } finally {
      setLoading(false)
    }
  }

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    
    // Validate GSTIN format (15 characters)
    if (formData.gstin.length !== 15) {
      toast({
        title: "Invalid GSTIN",
        description: "GSTIN must be 15 characters",
        variant: "destructive",
      })
      return
    }

    try {
      setCreating(true)
      await gstApi.createOrganization(formData)
      toast({
        title: "Success",
        description: "Organization created successfully",
      })
      setIsDialogOpen(false)
      setFormData({ gstin: "", business_name: "", state_code: "" })
      loadOrganizations()
    } catch (error: any) {
      toast({
        title: "Error",
        description: error.message || "Failed to create organization",
        variant: "destructive",
      })
    } finally {
      setCreating(false)
    }
  }

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-[34px] font-bold leading-[41px] tracking-[0.37px]">Organizations</h1>
          <p className="mt-2 text-[17px] text-[var(--label-secondary)]">
            Manage your GST organizations
          </p>
        </div>
        <Button onClick={() => setIsDialogOpen(true)} className="bg-[var(--ios-blue)] text-white">
          <Plus className="mr-2 h-4 w-4" />
          Add Organization
        </Button>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-12">
          <p className="text-[var(--label-secondary)]">Loading...</p>
        </div>
      ) : organizations.length === 0 ? (
        <Card className="border-dashed">
          <CardContent className="flex flex-col items-center justify-center py-12">
            <Building2 className="h-12 w-12 text-[var(--label-tertiary)] mb-4" />
            <h3 className="text-[20px] font-semibold mb-2">No organizations yet</h3>
            <p className="text-[var(--label-secondary)] text-center mb-4">
              Create your first organization to start managing GST compliance
            </p>
            <Button onClick={() => setIsDialogOpen(true)} className="bg-[var(--ios-blue)] text-white">
              <Plus className="mr-2 h-4 w-4" />
              Add Organization
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {organizations.map((org) => (
            <Link key={org.id} href={`/gst/dashboard?org=${org.id}`}>
              <Card className="hover:border-[var(--ios-blue)] transition-all cursor-pointer h-full">
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <div className="rounded-full bg-[var(--ios-blue)]/10 p-3">
                      <Building2 className="h-6 w-6 text-[var(--ios-blue)]" />
                    </div>
                    <ArrowRight className="h-5 w-5 text-[var(--label-tertiary)]" />
                  </div>
                  <CardTitle className="text-[20px] mt-4">{org.business_name}</CardTitle>
                  <CardDescription className="font-mono text-[15px]">{org.gstin}</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="flex items-center justify-between text-[13px]">
                    <span className="text-[var(--label-secondary)]">State Code</span>
                    <span className="font-medium">{org.state_code}</span>
                  </div>
                </CardContent>
              </Card>
            </Link>
          ))}
        </div>
      )}

      <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Add Organization</DialogTitle>
            <DialogDescription>
              Enter your organization's GST details to get started
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleCreate}>
            <div className="space-y-4 py-4">
              <div className="space-y-2">
                <Label htmlFor="gstin">GSTIN</Label>
                <Input
                  id="gstin"
                  placeholder="15-character GSTIN"
                  maxLength={15}
                  value={formData.gstin}
                  onChange={(e) => setFormData({ ...formData, gstin: e.target.value.toUpperCase() })}
                  required
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="business_name">Business Name</Label>
                <Input
                  id="business_name"
                  placeholder="Enter business name"
                  value={formData.business_name}
                  onChange={(e) => setFormData({ ...formData, business_name: e.target.value })}
                  required
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="state_code">State Code</Label>
                <Input
                  id="state_code"
                  placeholder="e.g., 07 for Delhi"
                  maxLength={2}
                  value={formData.state_code}
                  onChange={(e) => setFormData({ ...formData, state_code: e.target.value })}
                  required
                />
              </div>
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsDialogOpen(false)}>
                Cancel
              </Button>
              <Button type="submit" disabled={creating} className="bg-[var(--ios-blue)] text-white">
                {creating ? "Creating..." : "Create Organization"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}

