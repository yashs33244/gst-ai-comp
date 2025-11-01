"use client"

import { useState, useEffect } from "react"
import { useSearchParams } from "next/navigation"
import { gstApi, Invoice } from "@/lib/gst-api"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Upload, FileSpreadsheet, Camera, Trash2, Check, X } from "lucide-react"
import { useToast } from "@/hooks/use-toast"

export default function InvoicesPage() {
  const { toast } = useToast()
  const searchParams = useSearchParams()
  const orgId = searchParams.get("org")
  
  const [invoices, setInvoices] = useState<Invoice[]>([])
  const [loading, setLoading] = useState(true)
  const [isUploadOpen, setIsUploadOpen] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)

  useEffect(() => {
    if (orgId) {
      loadInvoices()
    }
  }, [orgId])

  const loadInvoices = async () => {
    if (!orgId) return
    
    try {
      setLoading(true)
      const data = await gstApi.getInvoices({
        organization_id: orgId,
        page: 1,
        page_size: 100,
      })
      setInvoices(data.items || [])
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to load invoices",
        variant: "destructive",
      })
    } finally {
      setLoading(false)
    }
  }

  const handleFileUpload = async (file: File, type: "image" | "bulk") => {
    if (!orgId) return
    
    try {
      setUploading(true)
      
      if (type === "image") {
        await gstApi.uploadInvoice(orgId, file)
        toast({
          title: "Success",
          description: "Invoice uploaded successfully",
        })
      } else {
        const result = await gstApi.bulkImportInvoices(orgId, file)
        toast({
          title: "Success",
          description: `Imported ${result.success_count} invoices`,
        })
      }
      
      setIsUploadOpen(false)
      setSelectedFile(null)
      loadInvoices()
    } catch (error: any) {
      toast({
        title: "Error",
        description: error.message || "Failed to upload",
        variant: "destructive",
      })
    } finally {
      setUploading(false)
    }
  }

  const handleDelete = async (invoiceId: string) => {
    if (!orgId || !confirm("Are you sure you want to delete this invoice?")) return
    
    try {
      await gstApi.deleteInvoice(invoiceId, orgId)
      toast({
        title: "Success",
        description: "Invoice deleted successfully",
      })
      loadInvoices()
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to delete invoice",
        variant: "destructive",
      })
    }
  }

  if (!orgId) {
    return (
      <Card>
        <CardContent className="py-12 text-center">
          <p className="text-[var(--label-secondary)]">Please select an organization first</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-[34px] font-bold">Invoices</h1>
          <p className="mt-2 text-[17px] text-[var(--label-secondary)]">
            Upload and manage purchase invoices
          </p>
        </div>
        <Button onClick={() => setIsUploadOpen(true)} className="bg-[var(--ios-blue)] text-white">
          <Upload className="mr-2 h-4 w-4" />
          Upload Invoice
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-[13px] font-medium text-[var(--label-secondary)]">
              Total Invoices
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-[28px] font-bold">{invoices.length}</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-[13px] font-medium text-[var(--label-secondary)]">
              Reconciled
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-[28px] font-bold text-[var(--ios-green)]">
              {invoices.filter((i) => i.is_reconciled).length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-[13px] font-medium text-[var(--label-secondary)]">
              Pending
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-[28px] font-bold text-[var(--ios-orange)]">
              {invoices.filter((i) => !i.is_reconciled).length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-[13px] font-medium text-[var(--label-secondary)]">
              Total Value
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-[28px] font-bold">
              ₹{invoices.reduce((sum, i) => sum + i.total_value, 0).toLocaleString()}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Invoices Table */}
      <Card>
        <CardHeader>
          <CardTitle>All Invoices</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <p className="text-center py-8 text-[var(--label-secondary)]">Loading...</p>
          ) : invoices.length === 0 ? (
            <div className="text-center py-12">
              <Upload className="h-12 w-12 text-[var(--label-tertiary)] mx-auto mb-4" />
              <p className="text-[var(--label-secondary)]">No invoices yet</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b">
                    <th className="text-left py-3 px-4 text-[13px] font-medium text-[var(--label-secondary)]">
                      Invoice No
                    </th>
                    <th className="text-left py-3 px-4 text-[13px] font-medium text-[var(--label-secondary)]">
                      Seller GSTIN
                    </th>
                    <th className="text-left py-3 px-4 text-[13px] font-medium text-[var(--label-secondary)]">
                      Date
                    </th>
                    <th className="text-right py-3 px-4 text-[13px] font-medium text-[var(--label-secondary)]">
                      Taxable Value
                    </th>
                    <th className="text-right py-3 px-4 text-[13px] font-medium text-[var(--label-secondary)]">
                      Total Value
                    </th>
                    <th className="text-center py-3 px-4 text-[13px] font-medium text-[var(--label-secondary)]">
                      Status
                    </th>
                    <th className="text-center py-3 px-4 text-[13px] font-medium text-[var(--label-secondary)]">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {invoices.map((invoice) => (
                    <tr key={invoice.id} className="border-b hover:bg-[var(--fill-tertiary)]">
                      <td className="py-3 px-4 font-mono text-[15px]">{invoice.invoice_no}</td>
                      <td className="py-3 px-4 font-mono text-[13px]">{invoice.seller_gstin}</td>
                      <td className="py-3 px-4 text-[15px]">
                        {new Date(invoice.invoice_date).toLocaleDateString()}
                      </td>
                      <td className="py-3 px-4 text-right text-[15px]">
                        ₹{invoice.taxable_value.toLocaleString()}
                      </td>
                      <td className="py-3 px-4 text-right text-[15px] font-medium">
                        ₹{invoice.total_value.toLocaleString()}
                      </td>
                      <td className="py-3 px-4 text-center">
                        {invoice.is_reconciled ? (
                          <span className="inline-flex items-center gap-1 px-2 py-1 rounded-full bg-[var(--ios-green)]/10 text-[var(--ios-green)] text-[13px]">
                            <Check className="h-3 w-3" />
                            Reconciled
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 px-2 py-1 rounded-full bg-[var(--ios-orange)]/10 text-[var(--ios-orange)] text-[13px]">
                            <X className="h-3 w-3" />
                            Pending
                          </span>
                        )}
                      </td>
                      <td className="py-3 px-4 text-center">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleDelete(invoice.id)}
                          className="text-[var(--ios-red)]"
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Upload Dialog */}
      <Dialog open={isUploadOpen} onOpenChange={setIsUploadOpen}>
        <DialogContent className="sm:max-w-[600px]">
          <DialogHeader>
            <DialogTitle>Upload Invoices</DialogTitle>
            <DialogDescription>
              Upload invoice images or bulk import from CSV/Excel
            </DialogDescription>
          </DialogHeader>
          <Tabs defaultValue="image" className="w-full">
            <TabsList className="grid w-full grid-cols-2">
              <TabsTrigger value="image">
                <Camera className="mr-2 h-4 w-4" />
                Image/PDF
              </TabsTrigger>
              <TabsTrigger value="bulk">
                <FileSpreadsheet className="mr-2 h-4 w-4" />
                Bulk Import
              </TabsTrigger>
            </TabsList>
            <TabsContent value="image" className="space-y-4">
              <div className="border-2 border-dashed rounded-lg p-8 text-center">
                <Input
                  type="file"
                  accept="image/*,.pdf"
                  onChange={(e) => {
                    const file = e.target.files?.[0]
                    if (file) {
                      setSelectedFile(file)
                      handleFileUpload(file, "image")
                    }
                  }}
                  disabled={uploading}
                  className="hidden"
                  id="image-upload"
                />
                <label htmlFor="image-upload" className="cursor-pointer">
                  <Camera className="h-12 w-12 mx-auto mb-4 text-[var(--label-tertiary)]" />
                  <p className="font-medium mb-1">Click to upload invoice</p>
                  <p className="text-[13px] text-[var(--label-secondary)]">
                    JPG, PNG, or PDF (max 10MB)
                  </p>
                </label>
              </div>
              {uploading && <p className="text-center text-[var(--ios-blue)]">Uploading...</p>}
            </TabsContent>
            <TabsContent value="bulk" className="space-y-4">
              <div className="border-2 border-dashed rounded-lg p-8 text-center">
                <Input
                  type="file"
                  accept=".csv,.xlsx"
                  onChange={(e) => {
                    const file = e.target.files?.[0]
                    if (file) {
                      setSelectedFile(file)
                      handleFileUpload(file, "bulk")
                    }
                  }}
                  disabled={uploading}
                  className="hidden"
                  id="bulk-upload"
                />
                <label htmlFor="bulk-upload" className="cursor-pointer">
                  <FileSpreadsheet className="h-12 w-12 mx-auto mb-4 text-[var(--label-tertiary)]" />
                  <p className="font-medium mb-1">Click to upload CSV/Excel</p>
                  <p className="text-[13px] text-[var(--label-secondary)]">
                    CSV or XLSX format
                  </p>
                </label>
              </div>
              {uploading && <p className="text-center text-[var(--ios-blue)]">Processing...</p>}
              <Button variant="outline" className="w-full" onClick={() => window.open("/api/gst/invoices/template/csv")}>
                Download Template
              </Button>
            </TabsContent>
          </Tabs>
        </DialogContent>
      </Dialog>
    </div>
  )
}

