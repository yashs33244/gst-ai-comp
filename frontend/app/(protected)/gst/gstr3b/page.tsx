"use client"

import { useState } from "react"
import { useSearchParams } from "next/navigation"
import { gstApi } from "@/lib/gst-api"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { FileText, Download } from "lucide-react"
import { useToast } from "@/hooks/use-toast"

export default function GSTR3BPage() {
  const { toast } = useToast()
  const searchParams = useSearchParams()
  const orgId = searchParams.get("org")
  
  const [returnPeriod, setReturnPeriod] = useState("")
  const [financialYear, setFinancialYear] = useState("")
  const [generating, setGenerating] = useState(false)
  const [report, setReport] = useState<any>(null)

  const handleGenerate = async () => {
    if (!orgId || !returnPeriod || !financialYear) {
      toast({
        title: "Error",
        description: "Please fill all required fields",
        variant: "destructive",
      })
      return
    }
    
    try {
      setGenerating(true)
      const data = await gstApi.generateGSTR3B({
        organization_id: orgId,
        return_period: returnPeriod,
        financial_year: financialYear,
      })
      setReport(data)
      toast({
        title: "Success",
        description: "GSTR-3B report generated successfully",
      })
    } catch (error: any) {
      toast({
        title: "Error",
        description: error.message || "Failed to generate report",
        variant: "destructive",
      })
    } finally {
      setGenerating(false)
    }
  }

  const getCurrentFinancialYear = () => {
    const today = new Date()
    const year = today.getFullYear()
    const month = today.getMonth()
    
    // Financial year starts in April (month 3)
    if (month < 3) {
      return `${year - 1}-${year}`
    }
    return `${year}-${year + 1}`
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
      <div>
        <h1 className="text-[34px] font-bold">GSTR-3B</h1>
        <p className="mt-2 text-[17px] text-[var(--label-secondary)]">
          Generate and file your monthly GSTR-3B returns
        </p>
      </div>

      {/* Generation Form */}
      <Card>
        <CardHeader>
          <CardTitle>Generate GSTR-3B Return</CardTitle>
          <CardDescription>
            Enter the details to generate your GSTR-3B report
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="financial_year">Financial Year</Label>
              <Select value={financialYear} onValueChange={setFinancialYear}>
                <SelectTrigger id="financial_year">
                  <SelectValue placeholder="Select FY" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="2024-2025">FY 2024-25</SelectItem>
                  <SelectItem value="2023-2024">FY 2023-24</SelectItem>
                  <SelectItem value="2022-2023">FY 2022-23</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2">
              <Label htmlFor="return_period">Return Period</Label>
              <Input
                id="return_period"
                type="month"
                value={returnPeriod}
                onChange={(e) => setReturnPeriod(e.target.value)}
                placeholder="YYYY-MM"
              />
            </div>
          </div>
          <Button 
            onClick={handleGenerate} 
            disabled={generating}
            className="w-full bg-[var(--ios-blue)] text-white"
          >
            <FileText className="mr-2 h-4 w-4" />
            {generating ? "Generating..." : "Generate GSTR-3B"}
          </Button>
        </CardContent>
      </Card>

      {/* Report Summary */}
      {report && (
        <>
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle>Report Summary</CardTitle>
                  <CardDescription>
                    Period: {report.return_period} | FY: {report.financial_year}
                  </CardDescription>
                </div>
                <Button variant="outline">
                  <Download className="mr-2 h-4 w-4" />
                  Export JSON
                </Button>
              </div>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Table 3.1 - Tax on outward and reverse charge inward supplies */}
              <div>
                <h3 className="text-[17px] font-semibold mb-3">3.1 Outward & Reverse Charge</h3>
                <div className="grid gap-4 md:grid-cols-2">
                  <div className="p-4 rounded-lg bg-[var(--fill-tertiary)]">
                    <p className="text-[13px] text-[var(--label-secondary)] mb-1">Outward Taxable Supplies</p>
                    <p className="text-[24px] font-bold">₹{report.table_3_1?.outward_taxable?.toLocaleString() || 0}</p>
                  </div>
                  <div className="p-4 rounded-lg bg-[var(--fill-tertiary)]">
                    <p className="text-[13px] text-[var(--label-secondary)] mb-1">Outward Tax</p>
                    <p className="text-[24px] font-bold">₹{report.table_3_1?.outward_tax?.toLocaleString() || 0}</p>
                  </div>
                </div>
              </div>

              {/* Table 4 - Eligible ITC */}
              <div>
                <h3 className="text-[17px] font-semibold mb-3">4. Eligible ITC</h3>
                <div className="grid gap-4 md:grid-cols-3">
                  <div className="p-4 rounded-lg bg-[var(--ios-green)]/10">
                    <p className="text-[13px] text-[var(--label-secondary)] mb-1">IGST</p>
                    <p className="text-[20px] font-bold text-[var(--ios-green)]">
                      ₹{report.table_4?.igst?.toLocaleString() || 0}
                    </p>
                  </div>
                  <div className="p-4 rounded-lg bg-[var(--ios-green)]/10">
                    <p className="text-[13px] text-[var(--label-secondary)] mb-1">CGST</p>
                    <p className="text-[20px] font-bold text-[var(--ios-green)]">
                      ₹{report.table_4?.cgst?.toLocaleString() || 0}
                    </p>
                  </div>
                  <div className="p-4 rounded-lg bg-[var(--ios-green)]/10">
                    <p className="text-[13px] text-[var(--label-secondary)] mb-1">SGST</p>
                    <p className="text-[20px] font-bold text-[var(--ios-green)]">
                      ₹{report.table_4?.sgst?.toLocaleString() || 0}
                    </p>
                  </div>
                </div>
                <div className="mt-4 p-4 rounded-lg bg-[var(--ios-green)]/5 border border-[var(--ios-green)]/30">
                  <div className="flex items-center justify-between">
                    <span className="text-[15px] font-medium">Total Eligible ITC</span>
                    <span className="text-[28px] font-bold text-[var(--ios-green)]">
                      ₹{((report.table_4?.igst || 0) + (report.table_4?.cgst || 0) + (report.table_4?.sgst || 0)).toLocaleString()}
                    </span>
                  </div>
                </div>
              </div>

              {/* Table 6 - Net Payable */}
              <div>
                <h3 className="text-[17px] font-semibold mb-3">6. Payment of Tax</h3>
                <div className="grid gap-4 md:grid-cols-3">
                  <div className="p-4 rounded-lg bg-[var(--ios-red)]/10">
                    <p className="text-[13px] text-[var(--label-secondary)] mb-1">IGST Payable</p>
                    <p className="text-[20px] font-bold text-[var(--ios-red)]">
                      ₹{report.table_6?.igst_payable?.toLocaleString() || 0}
                    </p>
                  </div>
                  <div className="p-4 rounded-lg bg-[var(--ios-red)]/10">
                    <p className="text-[13px] text-[var(--label-secondary)] mb-1">CGST Payable</p>
                    <p className="text-[20px] font-bold text-[var(--ios-red)]">
                      ₹{report.table_6?.cgst_payable?.toLocaleString() || 0}
                    </p>
                  </div>
                  <div className="p-4 rounded-lg bg-[var(--ios-red)]/10">
                    <p className="text-[13px] text-[var(--label-secondary)] mb-1">SGST Payable</p>
                    <p className="text-[20px] font-bold text-[var(--ios-red)]">
                      ₹{report.table_6?.sgst_payable?.toLocaleString() || 0}
                    </p>
                  </div>
                </div>
              </div>

              <div className="pt-4 border-t">
                <div className="flex items-center justify-between p-4 rounded-lg bg-[var(--ios-blue)]/5 border border-[var(--ios-blue)]/30">
                  <span className="text-[17px] font-semibold">Net Tax Liability</span>
                  <span className="text-[32px] font-bold text-[var(--ios-blue)]">
                    ₹{((report.table_6?.igst_payable || 0) + (report.table_6?.cgst_payable || 0) + (report.table_6?.sgst_payable || 0)).toLocaleString()}
                  </span>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Export Options</CardTitle>
              <CardDescription>Download your GSTR-3B report in various formats</CardDescription>
            </CardHeader>
            <CardContent className="grid gap-4 md:grid-cols-3">
              <Button variant="outline" className="h-20">
                <div className="text-center">
                  <FileText className="h-6 w-6 mx-auto mb-2" />
                  <p className="font-medium">JSON</p>
                </div>
              </Button>
              <Button variant="outline" className="h-20">
                <div className="text-center">
                  <FileText className="h-6 w-6 mx-auto mb-2" />
                  <p className="font-medium">Excel</p>
                </div>
              </Button>
              <Button variant="outline" className="h-20">
                <div className="text-center">
                  <FileText className="h-6 w-6 mx-auto mb-2" />
                  <p className="font-medium">PDF</p>
                </div>
              </Button>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  )
}

