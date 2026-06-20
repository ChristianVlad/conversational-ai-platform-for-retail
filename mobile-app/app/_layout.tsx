// app/_layout.tsx
import React, { useEffect, useState } from 'react'
import { CartProvider } from '@/components/CartContext'
import { Stack } from 'expo-router/stack'
import { RootSiblingParent } from 'react-native-root-siblings'
import { useFonts } from 'expo-font'
import { NativeWindStyleSheet } from 'nativewind'
import { onAuthChange } from '../services/auth'
import { User } from 'firebase/auth'

NativeWindStyleSheet.setOutput({
  default: 'native',
})

export default function RootLayout() {
  const [fontsLoaded] = useFonts({
    'Sora-Regular': require('../assets/fonts/Sora-Regular.ttf'),
    'Sora-SemiBold': require('../assets/fonts/Sora-SemiBold.ttf'),
    'Sora-Bold': require('../assets/fonts/Sora-Bold.ttf'),
  })

  const [user, setUser] = useState<User | null>(null)
  const [initializing, setInitializing] = useState(true)

  useEffect(() => {
    const unsubscribe = onAuthChange((u) => {
      setUser(u)
      if (initializing) setInitializing(false)
    })
    return unsubscribe
  }, [])

  if (!fontsLoaded || initializing) {
    return null
  }

  return (
    <CartProvider>
      <RootSiblingParent>
        <Stack screenOptions={{ headerShown: false }}>
          {user ? (
            <>
              <Stack.Screen name="(tabs)" />
              <Stack.Screen name="details" options={{ headerShown: true }} />
              <Stack.Screen name="thankyou" />
            </>
          ) : (
            <>
              <Stack.Screen name="index" />
              <Stack.Screen name="register" />
            </>
          )}
        </Stack>
      </RootSiblingParent>
    </CartProvider>
  )
}

