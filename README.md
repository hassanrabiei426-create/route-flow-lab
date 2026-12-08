# Route & Flow Lab

مختبر تفاعلي لمقارنة خوارزميات المسارات في الشبكات (Dijkstra و BFS) عبر واجهة FastAPI وواجهة ويب، مع دعم التغليف الكامل عبر Docker.

## التشغيل عبر Docker

docker build -t route-flow-lab .
docker run -d --name route-flow-lab-container -p 8000:8000 route-flow-lab

بعد التشغيل، افتح:
- الواجهة التفاعلية: http://127.0.0.1:8000/
- توثيق API: http://127.0.0.1:8000/docs
- فحص الحالة: http://127.0.0.1:8000/health
