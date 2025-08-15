import Head from 'next/head'
import ChatInterface from '@/components/chat/ChatInterface'

export default function Home() {
  return (
    <>
      <Head>
        <title>3GPP Rel17 AI Assistant</title>
        <meta name="description" content="Advanced Physical Layer Engineering Support" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>
      
      <ChatInterface mode="basic" />
    </>
  )
}
