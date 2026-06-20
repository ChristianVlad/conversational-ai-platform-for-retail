/// <reference types="nativewind/types" />
import { ImageBackground } from 'react-native';
import React, { useState } from 'react'
import {
  Text,
  View,
  SafeAreaView,
  TextInput,
  TouchableOpacity,
  Alert,
  KeyboardAvoidingView,
  Platform,
} from 'react-native'
import { useRouter } from 'expo-router'
import { registerWithEmail } from '../services/auth'

export default function RegisterScreen() {
  const router = useRouter()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')

  const handleRegister = async () => {
    if (password !== confirm) {
      return Alert.alert('Error', 'Las contraseñas no coinciden')
    }
    try {
      await registerWithEmail(email.trim(), password)
      router.replace('/') // Vuelve a login (o podrías llamar al listener para que entre directo a la app)
    } catch (error: any) {
      Alert.alert('Register error', error.message)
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
          {/* Dark overlay */}
          <View className="absolute inset-0 bg-black opacity-50" />

          {/* Form container */}
          <View className="w-11/12 bg-white rounded-2xl p-6 shadow-md">
            <Text className="font-[Sora-SemiBold] text-2xl text-center text-gray-800 mb-6">
              Create Account
            </Text>

            {/* Email */}
            <View className="mb-4">
              <Text className="font-[Sora-Regular] text-gray-600 mb-1">Email</Text>
              <TextInput
                placeholder="example@domain.com"
                placeholderTextColor="#A0A0A0"
                keyboardType="email-address"
                autoCapitalize="none"
                className="border-b border-gray-300 pb-1 text-gray-900 font-[Sora-Regular]"
                onChangeText={setEmail}
                value={email}
              />
            </View>

            {/* Password */}
            <View className="mb-4">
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

            {/* Confirm Password */}
            <View className="mb-6">
              <Text className="font-[Sora-Regular] text-gray-600 mb-1">Confirm Password</Text>
              <TextInput
                placeholder="•••••••••"
                placeholderTextColor="#A0A0A0"
                secureTextEntry
                className="border-b border-gray-300 pb-1 text-gray-900 font-[Sora-Regular]"
                onChangeText={setConfirm}
                value={confirm}
              />
            </View>

            {/* Register button */}
            <TouchableOpacity
              onPress={handleRegister}
              className="bg-[#C57C3E] rounded-xl py-3 mb-4 shadow-sm"
            >
              <Text className="text-center text-white font-[Sora-SemiBold]">
                Sign Up
              </Text>
            </TouchableOpacity>

            {/* Back to login link */}
            <TouchableOpacity onPress={() => router.replace('/')} className="items-center">
              <Text className="text-center text-[#C57C3E] font-[Sora-Regular]">
                Already have an account? Log in
              </Text>
            </TouchableOpacity>
          </View>
        </ImageBackground>
      </KeyboardAvoidingView>
    </SafeAreaView>
  )
}
