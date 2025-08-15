import Head from 'next/head'
import ChatInterface from '@/components/chat/ChatInterface'

export default function Engineer() {
  return (
    <>
      <Head>
        <title>3GPP L1/L2 Engineering Assistant</title>
        <meta name="description" content="Specialized Physical Layer Engineering Support" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>
      
      <ChatInterface mode="engineer" />
    </>
  )
}
