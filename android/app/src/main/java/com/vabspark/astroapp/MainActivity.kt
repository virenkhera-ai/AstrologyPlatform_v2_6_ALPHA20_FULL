package com.vabspark.astroapp

import android.os.Bundle
import com.razorpay.Checkout
import com.razorpay.PaymentData
import com.razorpay.PaymentResultWithDataListener
import org.json.JSONObject
import androidx.lifecycle.lifecycleScope
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.clickable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.vabspark.astroapp.data.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private val Ink = Color(0xFF090909)
private val Panel = Color(0xFF191919)
private val Gold = Color(0xFFD9A441)
private val Cream = Color(0xFFFFF5EA)

class MainActivity : ComponentActivity(), PaymentResultWithDataListener {
    var paymentStatus by mutableStateOf<String?>(null)
        private set
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        ApiClient.initialize(this)
        Checkout.preload(applicationContext)
        setContent { AstroApp() }
    }
    fun startRazorpayCheckout(orderId: String, amountPaise: Int, currency: String, keyId: String, description: String) {
        try {
            val options = JSONObject().apply {
                put("name", "Astrology + Numerology")
                put("description", description)
                put("currency", currency)
                put("amount", amountPaise)
                put("order_id", orderId)
                put("key", keyId)
                put("theme", JSONObject().put("color", "#D9A441"))
            }
            paymentStatus = "Waiting for payment confirmation…"
            Checkout().open(this, options)
        } catch (e: Exception) {
            paymentStatus = "Unable to open secure checkout: ${e.message ?: "unknown error"}"
        }
    }
    override fun onPaymentSuccess(paymentId: String?, paymentData: PaymentData?) {
        val orderId = paymentData?.orderId
        val signature = paymentData?.signature
        if (orderId.isNullOrBlank() || paymentId.isNullOrBlank() || signature.isNullOrBlank()) {
            paymentStatus = "Payment callback was incomplete. Contact support before retrying."
            return
        }
        paymentStatus = "Payment received. Verifying securely…"
        lifecycleScope.launch {
            try {
                val verified = kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
                    ApiClient.api.verifyPayment(com.vabspark.astroapp.data.VerifyPaymentRequestDto(orderId, paymentId, signature))
                }
                paymentStatus = if (verified.status == "active") "Payment verified. Your plan is active." else "Payment verification is pending."
            } catch (_: Exception) {
                paymentStatus = "Payment received, but server verification is pending. Do not pay again; refresh your plan or contact support."
            }
        }
    }
    override fun onPaymentError(code: Int, description: String?, paymentData: PaymentData?) {
        paymentStatus = if (code == Checkout.PAYMENT_CANCELED) "Payment cancelled. Your existing plan remains unchanged." else "Payment failed: ${description ?: "Please try again."}"
    }
}

@Composable fun AstroApp() {
    var signedIn by remember { mutableStateOf(ApiClient.isSignedIn()) }
    var tab by remember { mutableStateOf("Home") }
    var chosen by remember { mutableStateOf<ConsultantDto?>(null) }
    var chosenConversationId by remember { mutableStateOf<Int?>(null) }
    MaterialTheme(colorScheme = darkColorScheme(primary = Gold, background = Ink, surface = Panel)) {
        if (!signedIn) LoginScreen(onSignedIn = { signedIn = true })
        else if (chosen != null) ChatScreen(chosen!!, initialConversationId = chosenConversationId,
            onBack = { chosen = null; chosenConversationId = null }, onOpenPlans = { chosen = null; chosenConversationId = null; tab = "Plans" })
        else Scaffold(containerColor = Ink, bottomBar = {
            NavigationBar(containerColor = Panel) { listOf("Home", "Consultants", "Chats", "Plans", "Profile").forEach { item ->
                NavigationBarItem(selected = tab == item, onClick = { tab = item }, icon = {}, label = { Text(item, fontSize = 10.sp) })
            } }
        }) { padding -> when (tab) {
            "Consultants" -> ConsultantScreen(Modifier.padding(padding), onSelect = { chosen = it })
            "Chats" -> ChatHistoryScreen(Modifier.padding(padding), onOpen = { convo ->
                val c = ConsultantDto(convo.consultant_id, "", convo.consultant_name, "", "")
                chosen = c
                chosenConversationId = convo.id
            })
            "Plans" -> PlansScreen(Modifier.padding(padding))
            "Profile" -> ProfileScreen(Modifier.padding(padding), onLogout = { ApiClient.clearSession(); signedIn = false })
            else -> HomeScreen(Modifier.padding(padding), onExplore = { tab = "Consultants" })
        } }
    }
}

@Composable private fun LoginScreen(onSignedIn: () -> Unit) {
    var phone by remember { mutableStateOf("+91") }; var otp by remember { mutableStateOf("") }
    var otpSent by remember { mutableStateOf(false) }; var busy by remember { mutableStateOf(false) }; var error by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()
    Column(Modifier.fillMaxSize().background(Ink).padding(24.dp), verticalArrangement = Arrangement.Center) {
        Text("ASTROLOGY + NUMEROLOGY", color = Gold, fontSize = 13.sp, fontWeight = FontWeight.Bold)
        Text("Welcome", color = Cream, fontSize = 30.sp, fontWeight = FontWeight.Bold)
        Text("Sign in with your mobile number", color = Cream.copy(.7f))
        Spacer(Modifier.height(24.dp))
        OutlinedTextField(phone, { phone = it }, label = { Text("Mobile number (+91...)") }, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Phone), modifier = Modifier.fillMaxWidth())
        if (otpSent) OutlinedTextField(otp, { otp = it.take(6) }, label = { Text("6-digit OTP") }, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number), modifier = Modifier.fillMaxWidth())
        error?.let { Text(it, color = Color(0xFFFF8A80)) }
        Spacer(Modifier.height(12.dp))
        Button(onClick = { scope.launch {
            busy = true; error = null
            try { withContext(Dispatchers.IO) { if (!otpSent) ApiClient.api.requestOtp(OtpRequestDto(phone.trim())) else {
                val session = ApiClient.api.verifyOtp(OtpVerifyDto(phone.trim(), otp)); ApiClient.saveSession(session)
            } }; if (otpSent) onSignedIn() else otpSent = true
            } catch (e: Exception) { error = "Request failed. Check number, OTP and server connection." } finally { busy = false }
        } }, enabled = !busy && phone.startsWith("+") && (!otpSent || otp.length == 6), modifier = Modifier.fillMaxWidth()) {
            Text(if (busy) "Please wait…" else if (otpSent) "Verify & Continue" else "Send OTP")
        }
        Text("OTP is delivered by the configured SMS provider. Never share it with anyone.", color = Cream.copy(.5f), fontSize = 11.sp)
    }
}

@Composable private fun HomeScreen(modifier: Modifier = Modifier, onExplore: () -> Unit) {
    Column(modifier.fillMaxSize().background(Ink).padding(20.dp)) {
        Text("Namaste", color = Cream, fontSize = 16.sp)
        Text("Discover your path", color = Gold, fontSize = 28.sp, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(20.dp))
        Card(colors = CardDefaults.cardColors(containerColor = Panel), shape = RoundedCornerShape(18.dp)) {
            Column(Modifier.padding(18.dp)) { Text("AI Astrology & Numerology", color = Cream, fontSize = 18.sp, fontWeight = FontWeight.SemiBold)
                Text("Personalized guidance based on your birth details", color = Cream.copy(.7f))
                Spacer(Modifier.height(12.dp)); Button(onClick = onExplore) { Text("Explore Consultants") }
            }
        }
    }
}

@Composable private fun ConsultantScreen(modifier: Modifier = Modifier, onSelect: (ConsultantDto) -> Unit) {
    var consultants by remember { mutableStateOf<List<ConsultantDto>>(emptyList()) }; var loading by remember { mutableStateOf(true) }; var error by remember { mutableStateOf<String?>(null) }
    LaunchedEffect(Unit) { try { consultants = withContext(Dispatchers.IO) { ApiClient.api.getConsultants() } } catch (_: Exception) { error = "Consultants could not be loaded. Check API URL and connection." } finally { loading = false } }
    Column(modifier.fillMaxSize().background(Ink).padding(20.dp)) {
        Text("Consultants", color = Cream, fontSize = 26.sp, fontWeight = FontWeight.Bold); Spacer(Modifier.height(14.dp))
        when { loading -> CircularProgressIndicator(color = Gold); error != null -> Text(error!!, color = Cream); consultants.isEmpty() -> Text("No consultants available.", color = Cream)
            else -> LazyColumn(verticalArrangement = Arrangement.spacedBy(12.dp)) { items(consultants) { c ->
                Card(onClick = { onSelect(c) }, colors = CardDefaults.cardColors(containerColor = Panel)) { Column(Modifier.padding(16.dp)) {
                    Text(c.display_name, color = Cream, fontWeight = FontWeight.SemiBold, fontSize = 18.sp); Text(c.role_label, color = Gold); Text(c.specialization, color = Cream.copy(.65f), fontSize = 12.sp)
                } }
            } }
        }
    }
}

@Composable private fun ChatHistoryScreen(modifier: Modifier = Modifier, onOpen: (ConversationDto) -> Unit) {
    var rows by remember { mutableStateOf<List<ConversationDto>>(emptyList()) }
    var loading by remember { mutableStateOf(true) }; var locked by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }; val scope = rememberCoroutineScope()
    fun load() { scope.launch { loading=true; error=null; try { rows=withContext(Dispatchers.IO) { ApiClient.api.conversations() } }
        catch (e: Exception) { locked=true; error="Chat history is available only while your plan validity is active. Credits are not required to view saved chats." }
        finally { loading=false } } }
    LaunchedEffect(Unit) { load() }
    Column(modifier.fillMaxSize().background(Ink).padding(20.dp)) {
        Text("Your Chats", color=Cream, fontSize=26.sp, fontWeight=FontWeight.Bold)
        Spacer(Modifier.height(12.dp))
        when { loading -> CircularProgressIndicator(color=Gold)
            error != null -> Column { Text(error!!, color=Gold); Text("Your saved conversations remain stored. Recharge to unlock them.", color=Cream.copy(.65f)); TextButton(onClick={load()}) { Text("Retry") } }
            rows.isEmpty() -> Text("No conversations yet.", color=Cream.copy(.65f))
            else -> LazyColumn(verticalArrangement=Arrangement.spacedBy(10.dp)) { items(rows) { row ->
                Card(onClick={onOpen(row)}, colors=CardDefaults.cardColors(containerColor=Panel), modifier=Modifier.fillMaxWidth()) {
                    // Per product rule: history rows show consultant name only, without role/subtitle.
                    Text(row.consultant_name, color=Cream, fontWeight=FontWeight.SemiBold, modifier=Modifier.padding(16.dp))
                }
            } }
        }
    }
}

@Composable private fun PlansScreen(modifier: Modifier = Modifier) {
    val context = androidx.compose.ui.platform.LocalContext.current
    val activity = context as? MainActivity
    var plans by remember { mutableStateOf<List<PlanDto>>(emptyList()) }; var loading by remember { mutableStateOf(true) }
    var message by remember { mutableStateOf<String?>(null) }; var offers by remember { mutableStateOf<List<OfferDto>>(emptyList()) }; var entitlement by remember { mutableStateOf<EntitlementDto?>(null) }
    val scope= rememberCoroutineScope()
    LaunchedEffect(Unit) { try { val result=withContext(Dispatchers.IO) { ApiClient.api.plans() }; plans=result; offers=withContext(Dispatchers.IO) { ApiClient.api.offers() }; entitlement=withContext(Dispatchers.IO) { ApiClient.api.entitlement() } }
        catch (_: Exception) { message="Plans could not be loaded. Please retry." } finally { loading=false } }
    Column(modifier.fillMaxSize().background(Ink).padding(20.dp)) {
        Text("Membership Plans", color=Cream, fontSize=26.sp, fontWeight=FontWeight.Bold)
        entitlement?.let { Text("Available credits: ${it.total_credits}", color=Gold) }
        Text("Plan validity and credits are governed by the verified purchase. A new successful purchase immediately replaces the current plan.", color=Cream.copy(.65f), fontSize=12.sp)
        Spacer(Modifier.height(12.dp))
        if (loading) CircularProgressIndicator(color=Gold)
        else LazyColumn(verticalArrangement=Arrangement.spacedBy(12.dp)) { items(plans) { plan ->
            Card(colors=CardDefaults.cardColors(containerColor=Panel), modifier=Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp)) {
                    Text(plan.display_name, color=Cream, fontSize=18.sp, fontWeight=FontWeight.Bold)
                    Text("₹${plan.price_paise / 100}", color=Gold, fontSize=22.sp)
                    Text("${plan.paid_credits} paid + ${plan.bonus_credits} bonus credits", color=Cream)
                    val offer = offers.firstOrNull { it.plan_id == null || it.plan_id == plan.id }
                    offer?.let { activeOffer ->
                        Text("OFFER: ${activeOffer.title}", color=Gold, fontWeight=FontWeight.Bold)
                        Text(activeOffer.description, color=Cream.copy(.75f), fontSize=12.sp)
                        if (activeOffer.discount_percent > 0) Text("${activeOffer.discount_percent}% discount", color=Gold, fontSize=12.sp)
                        else if (activeOffer.discount_paise > 0) Text("₹${activeOffer.discount_paise / 100} off", color=Gold, fontSize=12.sp)
                        if (activeOffer.bonus_credits > 0) Text("Extra ${activeOffer.bonus_credits} bonus credits", color=Gold, fontSize=12.sp)
                        Text("Offer valid until ${activeOffer.ends_at}", color=Cream.copy(.55f), fontSize=10.sp)
                    }
                    Text("Validity: ${plan.validity_days} days", color=Cream.copy(.6f), fontSize=12.sp)
                    Button(onClick={ scope.launch { message="Creating secure payment order…"; try {
                        val order=withContext(Dispatchers.IO) { ApiClient.api.createPaymentOrder(CreateOrderRequestDto(plan.id, offer?.id)) }
                        if (activity == null) throw IllegalStateException("Payment activity unavailable")
                        activity.startRazorpayCheckout(order.order_id, order.amount_paise, order.currency, order.key_id, plan.display_name)
                        message="Secure Razorpay checkout opened. Your plan activates only after server-side payment verification."
                    } catch (_: Exception) { message="Could not create payment order. Please try again later." } } }) { Text("Continue to payment") }
                }
            }
        } }
        message?.let { Text(it, color=Gold, fontSize=12.sp) }
        activity?.paymentStatus?.let { status ->
            Text(status, color=if (status.contains("active", true)) Color(0xFF8FE3A0) else Gold, fontSize=12.sp)
            if (status.contains("plan is active", true)) {
                LaunchedEffect(status) { try { entitlement = withContext(Dispatchers.IO) { ApiClient.api.entitlement() } } catch (_: Exception) { } }
            }
        }
        Text("Payment activation is controlled by server verification and the Razorpay captured-payment check. Never share payment credentials.", color=Cream.copy(.5f), fontSize=11.sp)
    }
}

@Composable private fun CreditLedgerScreen(onBack: () -> Unit) {
    var rows by remember { mutableStateOf<List<LedgerDto>>(emptyList()) }; var error by remember { mutableStateOf<String?>(null) }
    LaunchedEffect(Unit) { try { rows=withContext(Dispatchers.IO) { ApiClient.api.creditLedger(100) } } catch (_: Exception) { error="Could not load credit transactions. Please retry." } }
    Column(Modifier.fillMaxSize().background(Ink).padding(20.dp)) {
        Text("Credit Transactions", color=Cream, fontSize=24.sp, fontWeight=FontWeight.Bold)
        TextButton(onClick=onBack) { Text("Back") }
        error?.let { Text(it, color=Gold) }
        LazyColumn(verticalArrangement=Arrangement.spacedBy(8.dp)) { items(rows) { item ->
            Card(colors=CardDefaults.cardColors(containerColor=Panel), modifier=Modifier.fillMaxWidth()) {
                Column(Modifier.padding(12.dp)) {
                    Text(item.event_type.replace('_',' '), color=Gold, fontWeight=FontWeight.SemiBold)
                    Text(item.description, color=Cream)
                    Text("Paid ${if(item.paid_delta>=0) "+" else ""}${item.paid_delta} · Bonus ${if(item.bonus_delta>=0) "+" else ""}${item.bonus_delta}", color=Cream.copy(.7f), fontSize=12.sp)
                    Text(item.created_at, color=Cream.copy(.45f), fontSize=10.sp)
                }
            }
        } }
    }
}

@Composable private fun ProfileScreen(modifier: Modifier = Modifier, onLogout: () -> Unit) {
    var name by remember { mutableStateOf("") }; var date by remember { mutableStateOf("1990-01-01") }; var time by remember { mutableStateOf("12:00:00") }
    var place by remember { mutableStateOf("") }; var gender by remember { mutableStateOf("Prefer not to say") }; var info by remember { mutableStateOf<String?>(null) }
    var credits by remember { mutableStateOf<EntitlementDto?>(null) }; var showLedger by remember { mutableStateOf(false) }; val scope = rememberCoroutineScope()
    if (showLedger) { CreditLedgerScreen(onBack={showLedger=false}); return }
    LaunchedEffect(Unit) { try { val p = withContext(Dispatchers.IO) { ApiClient.api.birthProfile() }; name=p.full_name; date=p.birth_date; time=p.birth_time ?: "12:00:00"; place=p.birth_place; gender=p.gender ?: gender } catch (_: Exception) { }; try { credits = withContext(Dispatchers.IO) { ApiClient.api.entitlement() } } catch (_: Exception) { } }
    Column(modifier.fillMaxSize().background(Ink).padding(20.dp)) {
        Text("My Profile", color = Cream, fontSize = 26.sp, fontWeight = FontWeight.Bold)
        Text("Credits: ${credits?.total_credits ?: 0}", color = Gold); Text(if (credits?.has_valid_plan == true) "Plan active" else "No active plan", color = Cream.copy(.65f))
        OutlinedButton(onClick={showLedger=true}, modifier=Modifier.fillMaxWidth()) { Text("View Credit Transactions") }
        Spacer(Modifier.height(12.dp))
        OutlinedTextField(name, { name=it }, label={ Text("Full name") }, modifier=Modifier.fillMaxWidth())
        OutlinedTextField(date, { date=it }, label={ Text("Birth date (YYYY-MM-DD)") }, modifier=Modifier.fillMaxWidth())
        OutlinedTextField(time, { time=it }, label={ Text("Birth time (HH:MM:SS)") }, modifier=Modifier.fillMaxWidth())
        OutlinedTextField(place, { place=it }, label={ Text("Birth place") }, modifier=Modifier.fillMaxWidth())
        OutlinedTextField(gender, { gender=it }, label={ Text("Gender (optional)") }, modifier=Modifier.fillMaxWidth())
        info?.let { Text(it, color=Gold, fontSize=12.sp) }
        Button(onClick={ scope.launch { try { withContext(Dispatchers.IO) { ApiClient.api.saveBirthProfile(BirthProfileDto(full_name=name, birth_date=date, birth_time=time.ifBlank { null }, birth_place=place, gender=gender)) }; info="Birth profile saved." } catch (_: Exception) { info="Could not save. Check date/time format and required fields." } } }, modifier=Modifier.fillMaxWidth()) { Text("Save Birth Profile") }
        OutlinedButton(onClick=onLogout, modifier=Modifier.fillMaxWidth()) { Text("Logout") }
    }
}

@Composable private fun ChatScreen(consultant: ConsultantDto, initialConversationId: Int? = null, onBack: () -> Unit, onOpenPlans: () -> Unit) {
    var message by remember { mutableStateOf("") }; var reply by remember { mutableStateOf("") }; var conversationId by remember { mutableStateOf(initialConversationId) }
    var history by remember { mutableStateOf<List<MessageDto>>(emptyList()) }; var credits by remember { mutableStateOf<Int?>(null) }; var busy by remember { mutableStateOf(false) }; var error by remember { mutableStateOf<String?>(null) }
    var showPurchaseDialog by remember { mutableStateOf(false) }; var planStillValid by remember { mutableStateOf(false) }
    val scope= rememberCoroutineScope()
    LaunchedEffect(Unit) { try { val e = withContext(Dispatchers.IO) { ApiClient.api.entitlement() }; credits = e.total_credits; planStillValid = e.has_valid_plan; if (e.has_valid_plan && e.total_credits <= 0) showPurchaseDialog = false } catch (_: Exception) { } }
    LaunchedEffect(initialConversationId) { if (initialConversationId != null) { try { history = withContext(Dispatchers.IO) { ApiClient.api.conversationMessages(initialConversationId) } } catch (_: Exception) { error="Chat history is locked. Renew your plan to view it." } } }
    Column(Modifier.fillMaxSize().background(Ink).padding(16.dp)) {
        Text("‹  ${consultant.display_name}", color=Gold, fontSize=22.sp, modifier=Modifier.fillMaxWidth())
        Text(consultant.role_label, color=Cream.copy(.6f)); Spacer(Modifier.height(12.dp))
        credits?.let { Text("Credits remaining: $it", color=Gold) }
        if (history.isNotEmpty()) LazyColumn(Modifier.weight(1f), verticalArrangement=Arrangement.spacedBy(8.dp)) { items(history) { item ->
            Card(colors=CardDefaults.cardColors(containerColor=Panel)) { Column(Modifier.padding(12.dp)) {
                Text(if(item.role=="user") "You" else consultant.display_name, color=Gold, fontSize=11.sp)
                Text(item.content, color=Cream)
            } }
        } } else if (reply.isNotBlank()) Card(colors=CardDefaults.cardColors(containerColor=Panel)) { Text(reply, color=Cream, modifier=Modifier.padding(16.dp)) }
        error?.let { Text(it, color=Color(0xFFFF8A80)) }
        Spacer(Modifier.weight(1f))
        OutlinedTextField(message, { message=it }, label={ Text("Write your question") }, modifier=Modifier.fillMaxWidth(), minLines=2)
        Button(onClick={ scope.launch { busy=true; error=null; try {
            val entitlement = withContext(Dispatchers.IO) { ApiClient.api.entitlement() }
            credits = entitlement.total_credits; planStillValid = entitlement.has_valid_plan
            if (!entitlement.has_valid_plan || entitlement.total_credits <= 0) { showPurchaseDialog = true }
            else { val result=withContext(Dispatchers.IO) { ApiClient.api.sendMessage(ChatRequestDto(consultant.id, conversation_id=conversationId, message=message, language="hi")) }; conversationId=result.conversation_id; reply=result.reply; credits=result.total_credits; message=""; history = withContext(Dispatchers.IO) { ApiClient.api.conversationMessages(result.conversation_id) }; if (result.total_credits <= 0) showPurchaseDialog = true }
        } catch (_: Exception) { error="Message could not be sent. Check your plan and available credits." } finally { busy=false } } }, enabled=message.isNotBlank() && !busy, modifier=Modifier.fillMaxWidth()) { Text(if (busy) "Sending…" else "Send message") }
        TextButton(onClick=onBack) { Text("Back to consultants") }
        if (showPurchaseDialog) AlertDialog(onDismissRequest={ showPurchaseDialog=false },
            title={ Text(if (planStillValid) "Your credits are finished" else "Plan required") },
            text={ Text(if (planStillValid) "Your subscription validity is still active, so your old chat history remains available. New messages are paused until you purchase a plan with credits." else "Your plan validity has ended. Purchase a plan to unlock chat history and start a new consultation.") },
            confirmButton={ TextButton(onClick=onOpenPlans) { Text("View plans & offers") } },
            dismissButton={ TextButton(onClick={ showPurchaseDialog=false }) { Text("Later") } })
    }
}
