package com.vabspark.astroapp.data

import android.content.Context
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import com.vabspark.astroapp.BuildConfig
import okhttp3.Interceptor
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.*

// Keep access/refresh tokens encrypted at rest on the device.
class TokenStore(context: Context) {
    private val masterKey = MasterKey.Builder(context).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build()
    private val prefs = EncryptedSharedPreferences.create(context, "astro_secure_session", masterKey,
        EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
        EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM)
    fun access() = prefs.getString("access", null)
    fun refresh() = prefs.getString("refresh", null)
    fun save(access: String, refresh: String) { prefs.edit().putString("access", access).putString("refresh", refresh).apply() }
    fun clear() { prefs.edit().clear().apply() }
}

data class ConsultantDto(val id: Int, val slug: String, val display_name: String, val role_label: String,
    val specialization: String, val description: String = "", val profile_image_url: String? = null,
    val language_codes: String = "hi,en")
data class OtpRequestDto(val phone_e164: String)
data class OtpResponseDto(val status: String, val expires_in: Int, val development_otp: String? = null)
data class OtpVerifyDto(val phone_e164: String, val code: String)
data class SessionDto(val access_token: String, val refresh_token: String, val expires_in: Int, val user_id: Int, val is_new_user: Boolean)
data class BirthProfileDto(val id: Int? = null, val full_name: String, val gender: String? = null, val birth_date: String,
    val birth_time: String? = null, val birth_time_accuracy: String = "exact", val birth_place: String,
    val latitude: Double? = null, val longitude: Double? = null, val timezone_name: String? = null)
data class EntitlementDto(val has_valid_plan: Boolean, val paid_credits: Int, val bonus_credits: Int, val total_credits: Int,
    val can_start_chat: Boolean, val can_view_history: Boolean, val credit_exhausted: Boolean = false,
    val history_access_reason: String? = null, val chat_access_reason: String? = null)
data class ChatRequestDto(val consultant_id: Int, val conversation_id: Int? = null, val message: String, val language: String)
data class ChatResponseDto(val conversation_id: Int, val reply: String, val credits_charged: Int, val total_credits: Int)
data class MeDto(val id: Int, val phone_e164: String, val display_name: String?, val preferred_language: String?)
data class PlanDto(val id: Int, val code: String, val display_name: String, val price_paise: Int,
    val paid_credits: Int, val bonus_credits: Int, val validity_days: Int)
data class ConversationDto(val id: Int, val consultant_id: Int, val consultant_name: String,
    val title: String, val created_at: String, val updated_at: String)
data class MessageDto(val id: Int, val role: String, val content: String, val created_at: String)
data class LedgerDto(val id: Int, val event_type: String, val paid_delta: Int, val bonus_delta: Int,
    val description: String, val created_at: String)
data class OfferDto(val id: Int, val code: String, val title: String, val description: String, val plan_id: Int?, val discount_percent: Int, val discount_paise: Int, val bonus_credits: Int, val starts_at: String, val ends_at: String, val is_active: Boolean)
data class CreateOrderRequestDto(val plan_id: Int, val offer_id: Int? = null)
data class CreateOrderResponseDto(val order_id: String, val amount_paise: Int, val currency: String, val key_id: String)
data class VerifyPaymentRequestDto(val razorpay_order_id: String, val razorpay_payment_id: String, val razorpay_signature: String)
data class VerifyPaymentResponseDto(val status: String, val subscription_id: Int, val expires_at: String)

interface AstroApi {
    @GET("api/v1/consultants") suspend fun getConsultants(): List<ConsultantDto>
    @POST("api/v1/auth/request-otp") suspend fun requestOtp(@Body body: OtpRequestDto): OtpResponseDto
    @POST("api/v1/auth/verify-otp") suspend fun verifyOtp(@Body body: OtpVerifyDto): SessionDto
    @GET("api/v1/me") suspend fun me(): MeDto
    @GET("api/v1/me/birth-profile") suspend fun birthProfile(): BirthProfileDto
    @PUT("api/v1/me/birth-profile") suspend fun saveBirthProfile(@Body body: BirthProfileDto): BirthProfileDto
    @GET("api/v1/me/entitlement") suspend fun entitlement(): EntitlementDto
    @GET("api/v1/plans") suspend fun plans(): List<PlanDto>
    @GET("api/v1/offers") suspend fun offers(@Query("plan_id") planId: Int? = null): List<OfferDto>
    @POST("api/v1/payments/orders") suspend fun createPaymentOrder(@Body body: CreateOrderRequestDto): CreateOrderResponseDto
    @POST("api/v1/payments/verify") suspend fun verifyPayment(@Body body: VerifyPaymentRequestDto): VerifyPaymentResponseDto
    @GET("api/v1/me/credit-ledger") suspend fun creditLedger(@Query("limit") limit: Int = 100): List<LedgerDto>
    @GET("api/v1/me/chat/conversations") suspend fun conversations(@Query("consultant_id") consultantId: Int? = null): List<ConversationDto>
    @GET("api/v1/me/chat/conversations/{conversationId}/messages") suspend fun conversationMessages(@Path("conversationId") conversationId: Int): List<MessageDto>
    @POST("api/v1/me/chat/messages") suspend fun sendMessage(@Body body: ChatRequestDto): ChatResponseDto
    @POST("api/v1/auth/logout") suspend fun logout()
}

object ApiClient {
    @Volatile private var tokenStore: TokenStore? = null
    fun initialize(context: Context) { tokenStore = TokenStore(context.applicationContext) }
    private val logging = HttpLoggingInterceptor().apply { level = if (BuildConfig.DEBUG) HttpLoggingInterceptor.Level.BASIC else HttpLoggingInterceptor.Level.NONE }
    private val http = OkHttpClient.Builder().addInterceptor(Interceptor { chain ->
        val request = chain.request().newBuilder().apply { tokenStore?.access()?.let { header("Authorization", "Bearer $it") } }.build()
        chain.proceed(request)
    }).addInterceptor(logging).build()
    val api: AstroApi by lazy {
        val base = BuildConfig.API_BASE_URL
        require(base.startsWith("https://")) { "Configure API_BASE_URL with an HTTPS endpoint" }
        Retrofit.Builder().baseUrl(if (base.endsWith("/")) base else "$base/").client(http)
            .addConverterFactory(GsonConverterFactory.create()).build().create(AstroApi::class.java)
    }
    fun saveSession(session: SessionDto) { tokenStore?.save(session.access_token, session.refresh_token) }
    fun clearSession() { tokenStore?.clear() }
    fun isSignedIn() = tokenStore?.access() != null
}
