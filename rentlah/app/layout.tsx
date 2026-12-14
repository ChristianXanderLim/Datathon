import type { Metadata } from 'next'
import './globals.css'
import './details.css'

export const metadata: Metadata = {
  title: 'RentLah | Singapore rental explorer',
  description:
    'Compare HDB rents across Singapore, see the cost per flatmate and weigh rent against MRT stops.',
  icons: { icon: '/favicon.svg' },
}
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-SG">
      <body>{children}</body>
    </html>
  )
}
