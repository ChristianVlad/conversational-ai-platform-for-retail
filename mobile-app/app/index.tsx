/// <reference types="nativewind/types" />
import React, { useEffect, useState } from 'react'
import {
  Text,
  View,
  SafeAreaView,
  ImageBackground,
  TextInput,
  TouchableOpacity,
  KeyboardAvoidingView,
  Platform,
  Alert,
} from 'react-native'
import { useRouter } from 'expo-router'
import { loginWithEmail, loginAnonymously, signInWithGoogle } from '../services/auth'
import * as Google from 'expo-auth-session/providers/google'
import * as WebBrowser from 'expo-web-browser'

WebBrowser.maybeCompleteAuthSession()

export default function LoginScreen() {
  const router = useRouter()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  // Configuración para Google Sign-In
  const [request, response, promptAsync] = Google.useAuthRequest({
    androidClientId: '<140307568045-hu0kpjq0op1lq7m4vl0uomlp888ghqg7.apps.googleusercontent.com>',
    webClientId: '140307568045-7uk2uhs3o69rbvfm8luhs3q14vd83m5u.apps.googleusercontent.com',
  })

  useEffect(() => {
    if (response?.type === 'success' && response.authentication) {
      const { idToken, accessToken } = response.authentication
      signInWithGoogle(idToken, accessToken)
        .then(() => {
          // Si todo sale bien con Google, forzamos navegación a Home
          router.replace('/(tabs)/home')
        })
        .catch((err) => {
          Alert.alert('Google Login Error', err.message)
        })
    }
  }, [response])

  const handleEmailLogin = async () => {
    try {
      await loginWithEmail(email.trim(), password)
      // Cuando Firebase completa el login, lo redirigimos a Home:
      router.replace('/(tabs)/home')
    } catch (error: any) {
      Alert.alert('Login error', error.message)
    }
  }

  const handleAnonymous = async () => {
    try {
      await loginAnonymously()
      // Al crear usuario anónimo en Firebase, redirigimos a Home:
      router.replace('/(tabs)/home')
    } catch (error: any) {
      Alert.alert('Anonymous login error', error.message)
    }
  }

  return (
    <SafeAreaView className="flex-1 bg-black">
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        className="flex-1"
      >
        <ImageBackground
          source={require('../assets/images/index_bg_image.png')}
          className="flex-1 justify-center items-center"
          imageStyle={{ opacity: 0.7 }}
        >
          {/* Overlay oscuro */}
          <View className="absolute inset-0 bg-black opacity-50" />

          {/* Tarjeta blanca central */}
          <View className="w-11/12 bg-white rounded-2xl p-6 shadow-md">
            <Text className="font-[Sora-SemiBold] text-2xl text-center text-gray-800 mb-6">
              Welcome back!
            </Text>

            {/* Input Email */}
            <View className="mb-4">
              <Text className="font-[Sora-Regular] text-gray-600 mb-1">E-mail address</Text>
              <TextInput
                placeholder="ejemplo@dominio.com"
                placeholderTextColor="#A0A0A0"
                keyboardType="email-address"
                autoCapitalize="none"
                className="border-b border-gray-300 pb-1 text-gray-900 font-[Sora-Regular]"
                onChangeText={setEmail}
                value={email}
              />
            </View>

            {/* Input Password */}
            <View className="mb-6">
              <Text className="font-[Sora-Regular] text-gray-600 mb-1">Password</Text>
              <TextInput
                placeholder="•••••••••"
                placeholderTextColor="#A0A0A0"
                secureTextEntry
                className="border-b border-gray-300 pb-1 text-gray-900 font-[Sora-Regular]"
                onChangeText={setPassword}
                value={password}
              />
            </View>

            {/* Botón iniciar sesión */}
            <TouchableOpacity
              onPress={handleEmailLogin}
              className="bg-[#C57C3E] rounded-xl py-3 mb-4 shadow-sm"
            >
              <Text className="text-center text-white font-[Sora-SemiBold]">
                Log in to your account
              </Text>
            </TouchableOpacity>

            {/* Enlace a registro */}
            <TouchableOpacity onPress={() => router.push('/register')} className="mb-6">
              <Text className="text-center text-[#C57C3E] font-[Sora-Regular]">
                Don't have an account yet? Register
              </Text>
            </TouchableOpacity>

            {/* Separador “o” */}
            <View className="flex-row items-center mb-4">
              <View className="flex-1 h-px bg-gray-300" />
              <Text className="px-2 text-gray-500 font-[Sora-Regular]">o</Text>
              <View className="flex-1 h-px bg-gray-300" />
            </View>

            {/* Botón: Continuar como invitado */}
            <TouchableOpacity onPress={handleAnonymous} className="mb-4 items-center">
              <Text className="text-gray-600 font-[Sora-Regular]">
                Continue as a guest
              </Text>
            </TouchableOpacity>

            {/* Botón: Google Sign In */}
            <TouchableOpacity
              onPress={() => promptAsync()}
              disabled={!request}
              className="flex-row justify-center items-center bg-white border border-gray-300 rounded-xl py-2"
            >
              <Text className="text-center text-gray-700 font-[Sora-Regular]">
                Sign in with Google
              </Text>
            </TouchableOpacity>
          </View>
        </ImageBackground>
      </KeyboardAvoidingView>
    </SafeAreaView>
  )
}
