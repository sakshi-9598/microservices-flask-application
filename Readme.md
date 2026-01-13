docker build -t api-gateway-service -f api-gateway/Dockerfile .

docker run --name api-gateway-service --env-file .env.docker -p 5000:5000 api-gateway-service:latest

=========================================================================================================

If mysql and redis are in my local and application is on contianer, then use --network=host (on env file or mysql url , keep it localhost)

docker run --name api-gateway-service --env-file .env.docker --network=host -d -p 5002:5002 product-image:latest
-------------------------------------------
 docker run -p 3000:80 --name frontend-service --network micro-net frontend-service:latest 

docker run --name api-gateway-service --network=host --env-file .env.docker -p 5000:5000 api-gateway:latest
docker run --name auth-service --env-file .env --network=host -d -p 5002:5002 auth-service
docker run -it --name product-service --env-file .env -d --network=host -p 5002:5002 product-image:latest
docker run --name order-service --network=host -p 5003:5003 --env-file .env order-service

docker run --name mysql -e MYSQL_ROOT_PASSWORD=123456 --network micro-net  -v $(pwd)/mysql/init.sql:/docker-entrypoint-initdb.d/init.sql mysql:8
docker run --name redis --network micro-net redis:7


=========================================================================================================

COPY --from=build /app/build /usr/share/nginx/html

Yeh line usually React / frontend apps ke Dockerfile mein hoti hai, jahan:

1️⃣ App Node.js se build hoti hai
2️⃣ Final output Nginx serve karta hai
3️⃣ Node.js final image mein nahi hota ❌
4️⃣ Image small, fast & secure hoti hai ✅

Break it down 🔎
   Part	                       Meaning
--from=build	         build stage se copy karo
/app/build	         React ka compiled output
/usr/share/nginx/html	 Nginx ka default web folder

👉 Matlab:
“Node build stage se React ke final files uthao
aur Nginx ke web directory mein daal do”

============================================================================================================


