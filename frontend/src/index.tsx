import { Hono } from 'hono'
import { cors } from 'hono/cors'
import { renderer } from './renderer'

const app = new Hono()

// Enable CORS for API communication
app.use('/api/*', cors())

// Serve static files - Vite will handle this automatically in dev mode
// In production (Cloudflare Pages), static files are served directly

// Use JSX renderer
app.use(renderer)

// Main application page
app.get('/', (c) => {
  return c.render(
    <html lang="th">
      <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Novel Similarity Analyzer - เครื่องมือวิเคราะห์ความคล้ายคลึงของนิยาย</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6.4.0/css/all.min.css" rel="stylesheet" />
        <link href="/static/styles.css" rel="stylesheet" />
        {/* Vis.js for interactive network visualization */}
        <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
        <link href="https://unpkg.com/vis-network/styles/vis-network.min.css" rel="stylesheet" type="text/css" />
      </head>
      <body class="bg-gray-50 min-h-screen">
        {/* Header */}
        <header class="bg-white shadow-sm border-b">
          <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <div class="flex items-center justify-between">
              <div class="flex items-center space-x-3">
                <div class="bg-blue-600 rounded-lg p-2">
                  <i class="fas fa-book-open text-white text-xl"></i>
                </div>
                <div>
                  <h1 class="text-2xl font-bold text-gray-900">Novel Similarity Analyzer</h1>
                  <p class="text-sm text-gray-600">เครื่องมือวิเคราะห์ความคล้ายคลึงของนิยายและเอกสาร</p>
                </div>
              </div>
              <div class="text-right">
                <div class="bg-green-100 text-green-800 text-xs px-2 py-1 rounded-full">
                  <i class="fas fa-circle text-green-500 mr-1"></i>
                  Ready
                </div>
              </div>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div id="app">
            {/* Upload Section */}
            <div class="bg-white rounded-lg shadow-md p-6 mb-8">
              <h2 class="text-xl font-semibold text-gray-900 mb-4">
                <i class="fas fa-upload mr-2 text-blue-600"></i>
                อัปโหลดไฟล์สำหรับวิเคราะห์
              </h2>
              
              <form id="analysisForm" enctype="multipart/form-data">
                {/* Input Files Section */}
                <div class="mb-6">
                  <label class="block text-sm font-medium text-gray-700 mb-2">
                    ไฟล์ที่ต้องการวิเคราะห์ (สูงสุด 60 ไฟล์)
                  </label>
                  
                  {/* File Upload Options */}
                  <div class="flex gap-3 mb-3">
                    <button type="button" id="selectFilesBtn" class="flex items-center px-3 py-2 bg-blue-100 text-blue-700 rounded-lg hover:bg-blue-200 transition-colors">
                      <i class="fas fa-file mr-2"></i>
                      เลือกไฟล์
                    </button>
                    <button type="button" id="selectFolderBtn" class="flex items-center px-3 py-2 bg-green-100 text-green-700 rounded-lg hover:bg-green-200 transition-colors">
                      <i class="fas fa-folder mr-2"></i>
                      เลือกโฟลเดอร์
                    </button>
                  </div>
                  
                  <div id="inputFilesDropzone" class="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-blue-400 transition-colors cursor-pointer">
                    <i class="fas fa-cloud-upload-alt text-4xl text-gray-400 mb-2"></i>
                    <p class="text-gray-600 mb-2">ลากไฟล์หรือโฟลเดอร์มาวางที่นี่ หรือใช้ปุ่มด้านบน</p>
                    <p class="text-sm text-gray-500">รองรับ .txt, .docx, .pdf (สูงสุด 60 ไฟล์)</p>
                    <input type="file" id="inputFiles" name="input_files" multiple accept=".txt,.docx,.pdf" class="hidden" />
                    <input type="file" id="inputFolder" name="input_folder" webkitdirectory directory multiple class="hidden" />
                  </div>
                  <div id="inputFilesList" class="mt-3"></div>
                </div>

                {/* Novel Naming Section */}
                <div class="mb-6">
                  <label for="novelNames" class="block text-sm font-medium text-gray-700 mb-2">
                    ตั้งชื่อนิยาย/เอกสาร (ไม่บังคับ)
                  </label>
                  <div class="bg-blue-50 border border-blue-200 rounded-lg p-4">
                    <div class="flex items-start space-x-2 mb-3">
                      <i class="fas fa-info-circle text-blue-600 mt-1"></i>
                      <p class="text-sm text-blue-800">
                        ใส่ชื่อสำหรับไฟล์หรือข้อความที่อัปโหลด เพื่อให้ง่ายต่อการระบุในผลลัพธ์ (แยกด้วยเครื่องหมายจุลภาค)
                      </p>
                    </div>
                    <input 
                      type="text" 
                      id="novelNames" 
                      name="novel_names" 
                      placeholder="เช่น: นิยายเรื่องที่ 1, บทความวิชาการ, เรื่องสั้น"
                      class="w-full px-3 py-2 border border-blue-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
                    />
                    <div id="novelNamesPreview" class="mt-2 text-sm text-gray-600"></div>
                  </div>
                </div>

                {/* Direct Text Input */}
                <div class="mb-6">
                  <label for="textInput" class="block text-sm font-medium text-gray-700 mb-2">
                    หรือใส่ข้อความโดยตรง
                  </label>
                  <textarea 
                    id="textInput" 
                    name="text_input" 
                    rows="4" 
                    placeholder="คัดลอกและวางข้อความที่ต้องการวิเคราะห์ที่นี่..."
                    class="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
                  ></textarea>
                </div>

                {/* Database File Section */}
                <div class="mb-6">
                  <label class="block text-sm font-medium text-gray-700 mb-2">
                    ไฟล์ฐานข้อมูล (.zip)
                  </label>
                  <div id="databaseDropzone" class="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-green-400 transition-colors cursor-pointer">
                    <i class="fas fa-database text-4xl text-gray-400 mb-2"></i>
                    <p class="text-gray-600 mb-2">ลากไฟล์ .zip ที่มีเอกสารฐานข้อมูลมาวางที่นี่</p>
                    <p class="text-sm text-gray-500">โครงสร้าง: database.zip/ประเภท/*.txt</p>
                    <input type="file" id="databaseFile" name="database_file" accept=".zip" class="hidden" />
                  </div>
                  <div id="databaseFileInfo" class="mt-3"></div>
                </div>

                {/* Parameters Section */}
                <div class="bg-gray-50 p-4 rounded-lg mb-6">
                  <h3 class="text-sm font-semibold text-gray-700 mb-3 flex items-center">
                    <i class="fas fa-sliders-h mr-2 text-blue-600"></i>
                    ตั้งค่าการวิเคราะห์
                  </h3>
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <label for="kNeighbors" class="block text-sm font-medium text-gray-700 mb-1">
                        <i class="fas fa-sort-numeric-up text-blue-500 mr-1"></i>
                        จำนวนผลลัพธ์ที่แสดง (K-Neighbors)
                      </label>
                      <input 
                        type="number" 
                        id="kNeighbors" 
                        name="k_neighbors" 
                        min="1" 
                        max="60" 
                        value="10"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
                      />
                      <p class="text-xs text-gray-500 mt-1">
                        จำนวนเอกสารที่คล้ายกันที่ต้องการดู (แนะนำ: 10)
                        <span class="block text-purple-600 mt-1 font-medium">
                          <i class="fas fa-project-diagram mr-1"></i>
                          Network Graph จะแสดงเฉพาะ Top-K ที่ตั้งค่า | Heatmap แสดงทั้งหมด
                        </span>
                      </p>
                      
                      {/* คำแนะนำการตั้งค่า K ตามจำนวนไฟล์ */}
                      <div class="mt-3 p-3 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-lg">
                        <p class="text-xs font-semibold text-blue-900 mb-2">
                          <i class="fas fa-lightbulb mr-1 text-yellow-500"></i>
                          คำแนะนำการตั้งค่า K-Neighbors:
                        </p>
                        <ul class="text-xs text-blue-800 space-y-1">
                          <li>• <strong>K = 5-10:</strong> เหมาะสำหรับ 10-30 ไฟล์</li>
                          <li>• <strong>K = 10-15:</strong> เหมาะสำหรับ 30-50 ไฟล์</li>
                          <li>• <strong>K = 15-20:</strong> สำหรับ 50-60 ไฟล์ (Graph อาจดูแน่น)</li>
                        </ul>
                        <p class="text-xs text-indigo-700 mt-2 pt-2 border-t border-blue-200">
                          <i class="fas fa-info-circle mr-1"></i>
                          หากมี 60 ไฟล์: Heatmap แสดง Top 30×30 โดยเรียงตาม Similarity Score | Network Graph ที่ K=10 มี 600 edges
                        </p>
                      </div>
                    </div>
                    <div>
                      <label for="similarThreshold" class="block text-sm font-medium text-gray-700 mb-1">
                        <i class="fas fa-balance-scale text-green-500 mr-1"></i>
                        ค่าเกณฑ์ความเหมือน (Similarity Threshold)
                      </label>
                      <input 
                        type="number" 
                        id="similarThreshold" 
                        name="similar_threshold" 
                        min="0" 
                        max="1" 
                        step="0.05" 
                        value="0.50"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
                      />
                      <p class="text-xs text-gray-500 mt-1">
                        คะแนนขั้นต่ำที่ถือว่าเหมือนกัน (0.0-1.0)
                        <span class="block text-amber-600 mt-0.5">
                          • &ge; 0.80 = เสี่ยงลอกเลียนแบบ | 0.50 ถึง 0.79 = แนวเดียวกัน | &lt; 0.50 = ไม่เหมือน
                        </span>
                      </p>
                    </div>
                  </div>
                  
                  {/* Hidden dup_threshold - ใช้ค่าเดียวกับ similar_threshold + 0.3 */}
                  <input type="hidden" id="dupThreshold" name="dup_threshold" value="0.80" />
                </div>

                {/* Submit Button */}
                <div class="text-center">
                  <button 
                    type="submit" 
                    id="analyzeBtn"
                    class="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-8 rounded-lg transition-colors inline-flex items-center"
                  >
                    <i class="fas fa-chart-line mr-2"></i>
                    เริ่มวิเคราะห์
                  </button>
                </div>
              </form>
            </div>

            {/* Loading Section */}
            <div id="loadingSection" class="bg-white rounded-lg shadow-md p-6 mb-8 hidden">
              <div class="text-center">
                <div class="inline-flex items-center">
                  <div class="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600 mr-3"></div>
                  <span class="text-lg">กำลังประมวลผล...</span>
                </div>
                <div class="mt-4 bg-gray-200 rounded-full h-2">
                  <div id="progressBar" class="bg-blue-600 h-2 rounded-full transition-all duration-500" style="width: 0%"></div>
                </div>
                <p id="loadingStatus" class="text-sm text-gray-600 mt-2">กำลังเตรียมไฟล์...</p>
              </div>
            </div>

            {/* Results Section */}
            <div id="resultsSection" class="hidden">
              {/* Results content will be dynamically generated here */}
            </div>
          </div>
        </main>

        {/* Footer */}
        <footer class="bg-white border-t mt-12">
          <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <div class="text-center text-gray-600">
              <p>&copy; 2025 Novel Similarity Analyzer. สร้างด้วย FastAPI + Hono + Cloudflare Pages</p>
            </div>
          </div>
        </footer>

        {/* Scripts */}
        <script src="https://cdn.jsdelivr.net/npm/axios@1.6.0/dist/axios.min.js"></script>
        <script src="/static/network-interactive.js"></script>
        <script src="/static/app.js"></script>
      </body>
    </html>
  )
})

// API proxy endpoints (if needed for CORS)
app.get('/api/health', async (c) => {
  try {
    // In production, this would proxy to your FastAPI backend
    const backendUrl = 'http://localhost:8000' // Change to your backend URL
    const response = await fetch(`${backendUrl}/api/health`)
    const data = await response.json()
    return c.json(data)
  } catch (error) {
    return c.json({ status: 'backend_unavailable', message: 'Backend service is not available' }, 503)
  }
})

export default app