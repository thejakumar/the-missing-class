"""Lessons from Day 2 on. Each page appears once its day is listed under "live" in course.json."""
CLIENT = '''from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
)

'''
COUNT = CLIENT + '''# Example prices, in dollars per million tokens
PRICE_IN = 1.00
PRICE_OUT = 5.00

response = client.responses.create(
    model="llama3.2:3b",
    input="Thanks!",
)

used = response.usage
cost = (used.input_tokens * PRICE_IN
        + used.output_tokens * PRICE_OUT) / 1_000_000

print(response.output_text)
print("Tokens in: ", used.input_tokens)
print("Tokens out:", used.output_tokens)
print(f"Cost: ${cost:.6f}")'''
GROW = CLIENT + '''lines = [
    "Thanks!",
    "My name is Asha.",
    "What should I cook tonight?",
    "How do I make it?",
    "Thanks!",
]

chat = ""
for line in lines:
    chat = chat + line + "\\n"
    response = client.responses.create(
        model="llama3.2:3b",
        input=chat,
    )
    chat = chat + response.output_text + "\\n"
    print(response.usage.input_tokens, "tokens in:", line)'''
TABLE = '''AIS = {
    "laptop": ["http://localhost:11434/v1", "NO_KEY_NEEDED", "llama3.2:3b"],
    "groq": ["https://api.groq.com/openai/v1", "GROQ_API_KEY", "openai/gpt-oss-20b"],
    "openai": ["https://api.openai.com/v1", "OPENAI_API_KEY", "gpt-6-luna"],
}
'''
BODY = '''address, key_name, model = AIS[USE]

client = OpenAI(
    base_url=address,
    api_key=os.environ.get(key_name, "no key"),
)

response = client.responses.create(
    model=model,
    input="In one sentence, what is an API?",
)
'''
THREE = 'import os\nfrom openai import OpenAI\n\nUSE = "laptop"   # laptop, groq or openai\n\n' + TABLE + '\n' + BODY + '\nprint(response.output_text)'
LOOP = '# Only list the ones you have a key for\nfor USE in ["laptop", "groq"]:\n' + '\n'.join('    ' + l if l else '' for l in (BODY + '\nprint(USE, "says:", response.output_text)').split('\n'))

def rows(r):
    top = max(n for _, n in r)
    return '<div class="bars">' + ''.join(f'<p><span>{s}</span><i style="width:{max(6, round(n / top * 100))}%"></i><b>{n}</b></p>' for s, n in r) + '</div>'

LESSONS = {
 2: dict(
  crumb='Stop 1: First calls', h1='Day 2: What you pay for when you use AI', img='img/day-02.jpg', alt='Same word. 10x the cost? Thanks is 27 tokens, then 285. Day 2 of 60',
  title='AI Tokens Explained: Why the Same Word Costs 10x More | Day 2',
  desc='What is a token, and why do AI services charge for them? Count tokens in Python and watch the same word cost over ten times more in a long chat.',
  video='Why the Same Word Costs 10x More: AI Tokens Explained', teaches=['What a token is', 'Read token usage from an AI response in Python', 'Why long chats cost more'],
  intro='Send an AI one word: "Thanks!" Later, at the end of a long chat, send it again. Same cost, or more? Count it yourself, free, on your own laptop.',
  need='You need the <a href="day-01.html">Day 1 setup</a>: Ollama open, the model downloaded and the Python library installed.',
  body=lambda code: f'''<section class="band wh"><div class="in nar"><h2>What is a token?</h2><p>An AI doesn't read letters or whole words. Your text is cut into small pieces called <b>tokens</b>, and each piece becomes a number.</p><p class="tks" role="img" aria-label="My name is Asha, cut into six tokens: My, name, is, Ash, a, full stop"><span>My</span><span>name</span><span>is</span><span class="y">Ash</span><span class="y">a</span><span>.</span></p><p>In English, one token is about four letters. Other languages can need far more. With Llama 3, "Thank you" is 2 tokens, and the same thing in Telugu, <span lang="te">ధన్యవాదాలు</span>, is 20.</p><p>Online services set two prices: one for tokens <b>in</b>, and one for tokens <b>out</b>. Out usually costs more. On your own laptop there's no bill, only a longer wait.</p></div></section>
<section class="band"><div class="in nar"><h2>Read the receipt</h2><p>Every response comes back with its token counts, in <code>response.usage</code>. Multiply each by its price, and divide by a million. The prices below are examples.</p>{code(COUNT, 'count_tokens.py')}{code('python count_tokens.py')}<p>You should see about 27 tokens in. "Thanks!" is only 2 of them. The other 25 are the envelope: notes that say who is speaking, and where each message starts and ends.</p></div></section>''',
  test='Watch a chat grow', ask='This program sends five messages, and the whole chat each time. The first and the last are both "Thanks!" Will they cost the same?', opts=['The same', 'The last costs more'],
  code=(GROW, 'growing_chat.py', 'python growing_chat.py'),
  why=lambda: '<h3>Same word, over ten times the tokens</h3>' + rows([('Thanks!', 27), ('My name is Asha.', 47), ('What should I cook tonight?', 68), ('How do I make it?', 123), ('Thanks!', 285)]) + '''<p class="fine">Tokens in, from an example run with sample replies. Your numbers will differ, but they only go up.</p><p>Each request is a new letter, so the program sends the whole chat again every time. <b>You're not paying for the word. You're paying for everything the AI reads before it.</b></p><p>Some services discount text they've just read, but the chat still keeps growing.</p>''',
  fix=[('The count is a little different from 27', 'You may be using another model. Each one cuts text in its own way.'), ('Connection error', 'Ollama isn\'t running. Open it and try again.')],
  puzzle='Change one word in <code>growing_chat.py</code>, so the last "Thanks!" costs the same as the first. What does the AI lose?',
  answer=lambda code: f'''<p>Send only the new line, not the whole chat:</p>{code('input=line,')}<p>Now both cost 27 tokens in. But the AI has lost the whole chat: your name, what you asked, everything. <b>Memory costs tokens.</b></p>''',
  recall=('Without looking back: which two things do you pay for?', 'Tokens in, and tokens out.'), nxt='one script, three AIs'),
 3: dict(
  crumb='Stop 1: First calls', h1='Day 3: One script, three AIs', img='img/day-03.jpg', alt='Switch AIs with one word: USE = groq. Day 3 of 60',
  title='Switch Between Ollama, Groq and OpenAI in Python | Day 3',
  desc='One Python script, three AI providers. Switch between Ollama, Groq and OpenAI by changing one word, and learn to keep your API key safe.',
  video='Switch Between 3 AIs by Changing One Word in Python', teaches=['Call different AI providers with the same code', 'Keep an API key out of your code', 'Read a 401 error'],
  intro='One question, three AIs in three places. How much of your program do you have to rewrite? Less than you think.',
  need='You need the <a href="day-01.html">Day 1 setup</a>. Your laptop works with no account. Groq and OpenAI are optional.',
  body=lambda code: f'''<section class="band wh"><div class="in nar"><h2>Only three things change</h2><p>Many AI services accept the same kind of letter, so your program can stay as it is. Only these change:</p><ul><li><b>Address:</b> which server gets the letter</li><li><b>Key:</b> proof that it's you</li><li><b>Model:</b> which AI should answer</li></ul>{code(THREE, 'three_ais.py')}{code('python three_ais.py')}<p>To switch, change the word <code>laptop</code> to <code>groq</code> or <code>openai</code>.</p></div></section>
<section class="band"><div class="in nar"><h2>Get a key, and keep it safe</h2><p>A key works like a bank card: whoever has it can spend your money. Never type it into your code, a screenshot or a chat. Keep it in your terminal, under a name.</p><ol class="st"><li><h3>Groq, free plan</h3><p>It runs open models online. It isn't Grok, from xAI. Make an account at <a href="https://console.groq.com">console.groq.com</a>, and create a key at <a href="https://console.groq.com/keys">console.groq.com/keys</a>. The free plan has a small daily limit, and limits change, so check your account's limits page.</p></li><li><h3>Save it in your terminal</h3><p>Windows PowerShell:</p>{code('$env:GROQ_API_KEY="your key"')}<p>Mac or Linux:</p>{code('export GROQ_API_KEY="your key"')}<p>Then run the program in that same window.</p></li><li><h3>OpenAI, paid and optional</h3><p>Create a key at <a href="https://platform.openai.com/api-keys">platform.openai.com/api-keys</a> and save it as <code>OPENAI_API_KEY</code> the same way. You pay per token, so set a spending limit first.</p></li></ol><p>If a key ever leaks, delete it and make a new one.</p></div></section>''',
  test='The switch test', ask='You want a different AI to answer. How much of the program changes?', opts=['All of it', 'Half of it', 'One word'],
  code=None,
  why=lambda: '''<h3>One word</h3><p>The program never changed. Only the letter's destination did. Each AI words its answer differently, because each one learned in its own way.</p><p><b>Which one should you use?</b> Your laptop when it's private. A fast service when you're in a hurry. A bigger model when the question is hard.</p>''',
  fix=[('401, or invalid API key', 'The letter arrived, but the server doesn\'t know you. Set the key again in this same terminal window.'), ('404, or model not found', 'The model name is wrong, or the model was retired. Check the provider\'s model list.'), ('429, or rate limit', 'Too many requests, or no credit left. Wait, or check your account.'), ('Connection error', 'If you picked laptop, open Ollama.')],
  puzzle='Ask two of them the same question in a single run. You only need to turn one line into a loop.',
  answer=lambda code: f'''<p>Delete the <code>USE</code> line, and replace everything below the table with this:</p>{code(LOOP)}<p>The loop picks a different row each time. Everything inside it stays the same.</p><p>Look closely at the answers. Ask the same AI twice, and even then the words change. Day 4 shows why.</p>''',
  recall=('Without looking back: which three things change?', 'The address. The key. The model.'), nxt='controlling length and randomness'),
}
