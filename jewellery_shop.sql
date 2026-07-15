-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: jewellery_shop
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `addresses`
--

DROP TABLE IF EXISTS `addresses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `addresses` (
  `address_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `address` text,
  `city` varchar(100) DEFAULT NULL,
  `state` varchar(100) DEFAULT NULL,
  `pincode` varchar(10) DEFAULT NULL,
  PRIMARY KEY (`address_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `addresses_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `addresses`
--

LOCK TABLES `addresses` WRITE;
/*!40000 ALTER TABLE `addresses` DISABLE KEYS */;
/*!40000 ALTER TABLE `addresses` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `appointment_bookings`
--

DROP TABLE IF EXISTS `appointment_bookings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `appointment_bookings` (
  `id` int NOT NULL AUTO_INCREMENT,
  `customer_name` varchar(255) NOT NULL,
  `email` varchar(255) NOT NULL,
  `phone` varchar(30) NOT NULL,
  `preferred_date` date NOT NULL,
  `preferred_time` varchar(20) NOT NULL,
  `notes` text,
  `status` varchar(50) DEFAULT 'Pending',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `appointment_bookings`
--

LOCK TABLES `appointment_bookings` WRITE;
/*!40000 ALTER TABLE `appointment_bookings` DISABLE KEYS */;
/*!40000 ALTER TABLE `appointment_bookings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `cart`
--

DROP TABLE IF EXISTS `cart`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cart` (
  `cart_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `product_id` int DEFAULT NULL,
  `quantity` int DEFAULT '1',
  PRIMARY KEY (`cart_id`),
  KEY `user_id` (`user_id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `cart_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `cart_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`)
) ENGINE=InnoDB AUTO_INCREMENT=73 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cart`
--

LOCK TABLES `cart` WRITE;
/*!40000 ALTER TABLE `cart` DISABLE KEYS */;
INSERT INTO `cart` VALUES (71,20,4,1);
/*!40000 ALTER TABLE `cart` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `categories`
--

DROP TABLE IF EXISTS `categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `categories` (
  `category_id` int NOT NULL AUTO_INCREMENT,
  `category_name` varchar(100) NOT NULL,
  `category_image` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`category_id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `categories`
--

LOCK TABLES `categories` WRITE;
/*!40000 ALTER TABLE `categories` DISABLE KEYS */;
INSERT INTO `categories` VALUES (1,'Gold Jewellery','gold.jpg'),(2,'Diamond Jewellery','diamond.jpg'),(3,'Silver Jewellery','silver.jpg'),(4,'Wedding Collection','wedding.jpg'),(5,'Gold Jewellery','gold.jpg'),(6,'Diamond Jewellery','diamond.jpg'),(7,'Silver Jewellery','silver.jpg'),(8,'Wedding Collection','wedding.jpg');
/*!40000 ALTER TABLE `categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `coupons`
--

DROP TABLE IF EXISTS `coupons`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `coupons` (
  `coupon_id` int NOT NULL AUTO_INCREMENT,
  `coupon_code` varchar(50) DEFAULT NULL,
  `discount` int DEFAULT NULL,
  `expiry_date` date DEFAULT NULL,
  PRIMARY KEY (`coupon_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `coupons`
--

LOCK TABLES `coupons` WRITE;
/*!40000 ALTER TABLE `coupons` DISABLE KEYS */;
/*!40000 ALTER TABLE `coupons` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `custom_design_requests`
--

DROP TABLE IF EXISTS `custom_design_requests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `custom_design_requests` (
  `id` int NOT NULL AUTO_INCREMENT,
  `customer_name` varchar(150) NOT NULL,
  `customer_email` varchar(150) DEFAULT NULL,
  `customer_phone` varchar(30) DEFAULT NULL,
  `budget` decimal(10,2) DEFAULT NULL,
  `design_notes` text,
  `sketch_path` varchar(255) DEFAULT NULL,
  `reference_image_path` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `status` varchar(30) DEFAULT 'received',
  `user_id` int DEFAULT NULL,
  `sketch_image` varchar(255) DEFAULT NULL,
  `reference_image` varchar(255) DEFAULT NULL,
  `description` text,
  `jewelry_type` varchar(255) DEFAULT NULL,
  `admin_quote` decimal(10,2) DEFAULT NULL,
  `admin_notes` text,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `custom_design_requests`
--

LOCK TABLES `custom_design_requests` WRITE;
/*!40000 ALTER TABLE `custom_design_requests` DISABLE KEYS */;
INSERT INTO `custom_design_requests` VALUES (1,'Asha','asha@example.com','9876543210',15000.00,'Need a slim ring','uploads/uploads\\custom_designs\\sketch_4117bff0.html',NULL,'2026-07-14 18:14:21','received',NULL,NULL,NULL,NULL,NULL,NULL,NULL),(2,'Uttam Thakur','uttamthakur1141@gmail.com','979540001',1500000.00,'hhyyyyyyyy','uploads/uploads\\custom_designs\\sketch_93c238ba.jpg','uploads/uploads\\custom_designs\\reference_70fd2c04.png','2026-07-14 18:49:03','received',NULL,NULL,NULL,NULL,NULL,NULL,NULL),(3,'Customer','','',12000.00,'Test request','sketch_1d3468ad-bcc2-4f71-98d3-a4048911f34a_base.html',NULL,'2026-07-15 00:12:57','Pending',1,'sketch_1d3468ad-bcc2-4f71-98d3-a4048911f34a_base.html',NULL,'Test request','Ring',NULL,NULL);
/*!40000 ALTER TABLE `custom_design_requests` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `gold_rates`
--

DROP TABLE IF EXISTS `gold_rates`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gold_rates` (
  `id` int NOT NULL AUTO_INCREMENT,
  `metal` varchar(20) NOT NULL,
  `label` varchar(50) NOT NULL,
  `rate` decimal(10,2) NOT NULL DEFAULT '0.00',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `gold_rates`
--

LOCK TABLES `gold_rates` WRITE;
/*!40000 ALTER TABLE `gold_rates` DISABLE KEYS */;
INSERT INTO `gold_rates` VALUES (1,'22k','22K Gold',8950.00,'2026-07-12 09:00:28','2026-07-12 09:00:28'),(2,'24k','24K Gold',13000.00,'2026-07-12 09:00:28','2026-07-12 09:00:44'),(3,'18k','18K Gold',7200.00,'2026-07-12 09:00:28','2026-07-12 09:00:28');
/*!40000 ALTER TABLE `gold_rates` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int DEFAULT NULL,
  `product_id` int DEFAULT NULL,
  `quantity` int DEFAULT NULL,
  `price` decimal(10,2) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `order_id` (`order_id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`order_id`),
  CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`)
) ENGINE=InnoDB AUTO_INCREMENT=49 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
INSERT INTO `order_items` VALUES (1,10,6,1,85999.00),(2,10,6,1,85999.00),(3,10,6,1,85999.00),(4,10,6,1,85999.00),(5,10,6,1,85999.00),(6,10,6,1,85999.00),(7,11,5,1,25999.00),(8,11,2,1,85999.00),(9,12,6,1,85999.00),(10,13,6,1,85999.00),(11,13,6,1,85999.00),(12,13,5,1,25999.00),(13,13,7,1,65999.00),(14,14,2,1,85999.00),(15,14,1,1,25999.00),(16,14,7,1,65999.00),(17,15,7,1,65999.00),(18,15,5,1,25999.00),(19,15,5,1,25999.00),(20,15,5,1,25999.00),(21,15,2,1,85999.00),(22,16,2,1,85999.00),(23,16,5,1,25999.00),(24,16,3,1,65999.00),(25,16,6,1,85999.00),(26,16,4,1,5999.00),(27,16,6,1,85999.00),(28,17,2,1,85999.00),(29,17,2,1,85999.00),(30,17,1,1,25999.00),(31,18,5,1,25999.00),(32,19,2,1,85999.00),(33,19,3,1,65999.00),(34,20,6,1,85999.00),(35,20,7,1,65999.00),(36,20,1,1,25999.00),(37,21,6,1,85999.00),(38,21,6,1,85999.00),(39,22,6,1,85999.00),(40,24,6,1,85999.00),(41,25,3,1,65999.00),(42,26,3,1,65999.00),(43,26,3,1,65999.00),(44,27,4,1,5999.00),(45,28,6,1,85999.00),(46,28,9,1,11111.00),(47,29,2,2,85999.00),(48,30,8,1,5999.00);
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `order_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `total` decimal(10,2) DEFAULT NULL,
  `status` varchar(50) DEFAULT NULL,
  `order_date` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `total_amount` decimal(10,2) NOT NULL DEFAULT '0.00',
  `order_number` varchar(50) DEFAULT NULL,
  `payment_method` varchar(20) NOT NULL DEFAULT 'COD',
  `shipping_name` varchar(100) DEFAULT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `address` text,
  `city` varchar(100) DEFAULT NULL,
  `pincode` varchar(20) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `coupon_code` varchar(50) DEFAULT NULL,
  `discount_amount` decimal(10,2) DEFAULT '0.00',
  `shipping_charge` decimal(10,2) DEFAULT '0.00',
  PRIMARY KEY (`order_id`),
  UNIQUE KEY `order_number` (`order_number`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=31 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (10,2,NULL,NULL,'2026-07-07 14:45:11',515994.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(11,2,NULL,NULL,'2026-07-07 14:46:40',111998.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(12,2,NULL,NULL,'2026-07-07 14:47:26',85999.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(13,2,NULL,NULL,'2026-07-07 14:49:01',263996.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(14,2,NULL,NULL,'2026-07-07 14:51:19',177997.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(15,2,NULL,NULL,'2026-07-07 14:54:48',229995.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(16,2,NULL,NULL,'2026-07-07 15:21:26',355994.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(17,2,NULL,NULL,'2026-07-07 15:26:01',197997.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(18,2,NULL,NULL,'2026-07-07 15:26:58',25999.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(19,2,NULL,NULL,'2026-07-07 15:31:34',151998.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(20,2,NULL,NULL,'2026-07-07 15:39:53',177997.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(21,2,NULL,NULL,'2026-07-07 15:54:25',171998.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(22,2,NULL,NULL,'2026-07-07 18:07:29',85999.00,NULL,'COD',NULL,NULL,NULL,NULL,NULL,NULL,'2026-07-07 18:17:16',NULL,0.00,0.00),(23,1,NULL,'Confirmed','2026-07-07 18:17:16',100.00,'TEST-ORDER','COD','Test','123','test@example.com','Addr','City','12345','2026-07-07 18:17:16',NULL,0.00,0.00),(24,2,NULL,'Confirmed','2026-07-07 18:17:57',85999.00,'RJ-20260708-53FEB2','COD','Uttam Thakur','9795700178','uttamthakur1141@gmail.com','kl;jgk;gji;','gui;gjk;g','22242742','2026-07-07 18:17:57',NULL,0.00,0.00),(25,2,NULL,'Confirmed','2026-07-07 19:12:59',65999.00,'RJ-20260708-18A074','COD','Uttam Thakur','9795700178','uttamthakur1141@gmail.com','dfghdfbhdf','dfndndf','n45257','2026-07-07 19:12:59',NULL,0.00,0.00),(26,2,NULL,'Pickup In Transit','2026-07-07 19:30:04',131998.00,'RJ-20260708-FCD028','COD','Uttam Thakur','9795700178','uttamthakur1141@gmail.com','safwsdgsdg','sdgsdg','sdgsdgsd','2026-07-07 19:30:04',NULL,0.00,0.00),(27,2,NULL,'Return Pickup Scheduled','2026-07-07 19:52:16',6178.97,'RJ-20260708-7A0718','COD','Uttam Thakur','9795700178','uttamthakur1141@gmail.com','wsfds','bgdfbdf','bdfbdfbdf','2026-07-07 19:52:16','',0.00,0.00),(28,2,NULL,'Return Request Rejected','2026-07-08 17:22:40',100023.30,'RJ-20260709-F2ED50','COD','Uttam Thakur','2622162+262621','uttamthakur1141@gmail.com','16262626','+622662','6206322','2026-07-08 17:22:40','',0.00,0.00),(29,2,NULL,'Confirmed','2026-07-10 11:23:33',177157.94,'RJ-20260710-F532D8','UPI','Uttam Thakur','9795700178','uttamthaku1@gmail.com','Huuuuuuui','basti','2721255','2026-07-10 11:23:33','',0.00,0.00),(30,2,NULL,'Confirmed','2026-07-11 20:30:54',6178.97,'RJ-20260712-AFBCAD','UPI','Uttam Thakur','9795700178','uttamthakur1141@gmail.com','efecscs','csscsc','272127','2026-07-11 20:30:54','',0.00,0.00);
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `password_change_requests`
--

DROP TABLE IF EXISTS `password_change_requests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `password_change_requests` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `email` varchar(255) DEFAULT NULL,
  `new_password_hash` varchar(255) DEFAULT NULL,
  `status` varchar(20) DEFAULT 'pending',
  `admin_note` text,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `password_change_requests`
--

LOCK TABLES `password_change_requests` WRITE;
/*!40000 ALTER TABLE `password_change_requests` DISABLE KEYS */;
INSERT INTO `password_change_requests` VALUES (1,2,'uttamthakur11411@gmail.com','scrypt:32768:8:1$LACzpDFySN6jX8Ss$045d855b4f9b87dc06dda1120d65d6dd7474da8687cc31e6454c36be9c0ca7360b18123b0e7b9f609aa826ce1ea332c224f6034698af78d7a493d5afb02b08ad','approved','','2026-07-11 00:08:01','2026-07-11 00:08:46'),(2,2,'uttamthakur11411@gmail.com','scrypt:32768:8:1$G28xv0XSz0pz4gbI$e8f9d95feebe993d05bfd32da8d8f37ae73496d79f73a654b921f76af375b9183c874691bb4679afc9d5070b718cdbb1056d931a120c21ee26d1e0fc337d6f73','pending',NULL,'2026-07-11 00:08:01','2026-07-11 00:08:01');
/*!40000 ALTER TABLE `password_change_requests` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payments`
--

DROP TABLE IF EXISTS `payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payments` (
  `payment_id` int NOT NULL AUTO_INCREMENT,
  `order_id` int DEFAULT NULL,
  `payment_method` varchar(50) DEFAULT NULL,
  `payment_status` varchar(50) DEFAULT NULL,
  `payment_date` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`payment_id`),
  KEY `order_id` (`order_id`),
  CONSTRAINT `payments_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`order_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payments`
--

LOCK TABLES `payments` WRITE;
/*!40000 ALTER TABLE `payments` DISABLE KEYS */;
/*!40000 ALTER TABLE `payments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `products`
--

DROP TABLE IF EXISTS `products`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `products` (
  `product_id` int NOT NULL AUTO_INCREMENT,
  `category_id` int DEFAULT NULL,
  `product_name` varchar(200) NOT NULL,
  `description` text,
  `price` decimal(10,2) NOT NULL,
  `stock` int DEFAULT '0',
  `weight` varchar(50) DEFAULT NULL,
  `purity` varchar(30) DEFAULT NULL,
  `image` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `category` varchar(100) DEFAULT NULL,
  `metal_type` varchar(50) DEFAULT NULL,
  `gemstone` varchar(50) DEFAULT NULL,
  `occasion` varchar(50) DEFAULT NULL,
  `gender` varchar(20) DEFAULT NULL,
  `rating` decimal(3,1) DEFAULT '4.5',
  PRIMARY KEY (`product_id`),
  KEY `fk_product_category` (`category_id`),
  CONSTRAINT `fk_product_category` FOREIGN KEY (`category_id`) REFERENCES `categories` (`category_id`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `products`
--

LOCK TABLES `products` WRITE;
/*!40000 ALTER TABLE `products` DISABLE KEYS */;
INSERT INTO `products` VALUES (1,1,'Gold Ring','Beautiful Gold Ring',25999.00,20,'10 gm','22K','jewellery_product_01.jpg','2026-07-06 10:53:15',NULL,NULL,NULL,NULL,NULL,4.5),(2,1,'Gold Necklace','Luxury Necklace',85999.00,10,'40 gm','22K','jewellery_product_02.png','2026-07-06 10:53:15',NULL,NULL,NULL,NULL,NULL,4.5),(3,2,'Diamond Ring','Premium Diamond Ring',65999.00,15,'8 gm','18K','jewellery_product_03.jpg','2026-07-06 10:53:15',NULL,NULL,NULL,NULL,NULL,4.5),(4,3,'Silver Bracelet','Pure Silver Bracelet',5999.00,25,'20 gm','925','jewellery_product_04.jpg','2026-07-06 10:53:15',NULL,NULL,NULL,NULL,NULL,4.5),(5,1,'Gold Ring','Beautiful Gold Ring',25999.00,20,'10 gm','22K','product_aab1389373cb422f86c044f9e0046dc5_clg_pic.png','2026-07-06 10:53:17','','','','','',4.5),(6,1,'Gold Necklace','Luxury Necklace',85999.00,10,'40 gm','22K','product_e6fd77a09a16454191ed1e493e638f54_singh.jpg','2026-07-06 10:53:17','','','','','',4.5),(7,2,'Diamond Ring','Premium Diamond Ring',65999.00,15,'8 gm','18K','product_ae78a36f25394c379e0a565b00f83ae9_Computer3.JPG','2026-07-06 10:53:17','','','','','',4.5),(8,3,'Silver Bracelet','Pure Silver Bracelet',5999.00,25,'20 gm','925','product_277b83ac6c1a4d109dc469c196a7cbf5_Computer4.JPG','2026-07-06 10:53:17','','','','','',4.5),(9,NULL,'herrrrrrrrrrrrrrrrrrrrrr','',1.00,10,'7272557','77','product_bcc848f613e34afb86965b97a76a10b5_1000095636.jpg','2026-07-07 20:44:41','dfgdfh','hjkhkhjkfh','khjkhjkjhk','jhkhjkhjkhjk','hjkhjkhjkhjkhjkkhj',4.5),(10,NULL,'Silver Brac','Purchaed this product ',82000.00,10,'72gm','12k','product_b248ab64f7d3455a8261dc0da571c619_Computer5.JPG','2026-07-11 18:13:17','Golden ','Silver','200','wedding','women',4.5);
/*!40000 ALTER TABLE `products` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `return_requests`
--

DROP TABLE IF EXISTS `return_requests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `return_requests` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `user_id` int NOT NULL,
  `request_type` varchar(20) NOT NULL DEFAULT 'return',
  `reason` text,
  `feedback` text,
  `image_path` varchar(255) DEFAULT NULL,
  `pickup_status` varchar(30) NOT NULL DEFAULT 'requested',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `request_option` varchar(20) NOT NULL DEFAULT 'refund',
  `admin_note` text,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `return_requests`
--

LOCK TABLES `return_requests` WRITE;
/*!40000 ALTER TABLE `return_requests` DISABLE KEYS */;
INSERT INTO `return_requests` VALUES (1,28,2,'return','sdfvsdf vdsfcvfvsvv','svsfdvsvsdvsdvcsdvcd','uploads\\returns\\return_28_3a4c58c721c9460b92da9e74bc56fbf8_Model.JPG','rejected','2026-07-08 18:12:06','2026-07-08 18:55:22','cancel','gbbbbbbbbbbbbbbb'),(2,28,2,'return','sdfvsdf vdsfcvfvsvv','svsfdvsvsdvsdvcsdvcd','uploads\\returns\\return_28_d99cb5fc8fb542959b5128ef21cf6b4a_1000095636.jpg','rejected','2026-07-08 18:12:06','2026-07-08 18:55:37','refund','bvvvvvvvvvvvvvvvvv'),(3,27,2,'return','आवश्यक कार्य हेतु','vzxvvzxvv','uploads\\returns\\return_27_ea303ff7a201486a87ed6376866d7f79_using_third_varaible_program_swap.JPG','pickup_scheduled','2026-07-08 18:56:44','2026-07-08 18:57:17','refund','hhhhhhhhhhhhh'),(4,26,2,'return','rvsdfvsd','vsdvsdv sdvsdcvsd','uploads\\returns\\return_26_4a5a08fe75c04c3b86bdf11350a0e4e5_WhatsApp_Image_2026-04-09_at_5.09.29_AM.jpeg','in_transit','2026-07-08 19:08:23','2026-07-11 18:17:41','refund',NULL);
/*!40000 ALTER TABLE `return_requests` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `reviews`
--

DROP TABLE IF EXISTS `reviews`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reviews` (
  `review_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `product_id` int DEFAULT NULL,
  `rating` int DEFAULT NULL,
  `review` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`review_id`),
  KEY `user_id` (`user_id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `reviews_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `reviews_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `reviews`
--

LOCK TABLES `reviews` WRITE;
/*!40000 ALTER TABLE `reviews` DISABLE KEYS */;
/*!40000 ALTER TABLE `reviews` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_login_activity`
--

DROP TABLE IF EXISTS `user_login_activity`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_login_activity` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `full_name` varchar(255) DEFAULT NULL,
  `email` varchar(255) DEFAULT NULL,
  `mobile` varchar(20) DEFAULT NULL,
  `password_hash` varchar(255) DEFAULT NULL,
  `login_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `login_method` varchar(30) DEFAULT 'email_password',
  `device_name` varchar(255) DEFAULT NULL,
  `ip_address` varchar(50) DEFAULT NULL,
  `user_agent` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_login_activity`
--

LOCK TABLES `user_login_activity` WRITE;
/*!40000 ALTER TABLE `user_login_activity` DISABLE KEYS */;
INSERT INTO `user_login_activity` VALUES (1,2,'Uttam Thakur','uttamthakur11411@gmail.com','9795700178','scrypt:32768:8:1$QYCD4O4BDrZlrqsB$287a3cbdb77bfdafd85d20105cc39bd392cb422911dfb09747a27f98f5ecda61fec28f0796ad1e13772caec9f075b8261a6be4b12ee035ca77ae13b2946bf1bb','2026-07-12 08:22:40','email_password','Windows Desktop','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36','2026-07-11 20:22:39'),(2,2,'Uttam Thakur','uttamthakur11411@gmail.com','9795700178','scrypt:32768:8:1$QYCD4O4BDrZlrqsB$287a3cbdb77bfdafd85d20105cc39bd392cb422911dfb09747a27f98f5ecda61fec28f0796ad1e13772caec9f075b8261a6be4b12ee035ca77ae13b2946bf1bb','2026-07-13 21:29:55','email_password','Windows Desktop','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36','2026-07-13 09:29:55'),(3,2,'Uttam Thakur','uttamthakur11411@gmail.com','9795700178','scrypt:32768:8:1$QYCD4O4BDrZlrqsB$287a3cbdb77bfdafd85d20105cc39bd392cb422911dfb09747a27f98f5ecda61fec28f0796ad1e13772caec9f075b8261a6be4b12ee035ca77ae13b2946bf1bb','2026-07-13 21:29:55','email_password','Windows Desktop','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36','2026-07-13 09:29:55'),(4,2,'Uttam Thakur','uttamthakur11411@gmail.com','9795700178','scrypt:32768:8:1$QYCD4O4BDrZlrqsB$287a3cbdb77bfdafd85d20105cc39bd392cb422911dfb09747a27f98f5ecda61fec28f0796ad1e13772caec9f075b8261a6be4b12ee035ca77ae13b2946bf1bb','2026-07-13 23:34:37','email_password','Windows Desktop','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36','2026-07-13 11:34:37'),(5,2,'Uttam Thakur','uttamthakur11411@gmail.com','9795700178','scrypt:32768:8:1$QYCD4O4BDrZlrqsB$287a3cbdb77bfdafd85d20105cc39bd392cb422911dfb09747a27f98f5ecda61fec28f0796ad1e13772caec9f075b8261a6be4b12ee035ca77ae13b2946bf1bb','2026-07-15 06:09:04','email_password','Windows Desktop','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36','2026-07-14 18:09:04'),(6,2,'Uttam Thakur','uttamthakur11411@gmail.com','9795700178','scrypt:32768:8:1$QYCD4O4BDrZlrqsB$287a3cbdb77bfdafd85d20105cc39bd392cb422911dfb09747a27f98f5ecda61fec28f0796ad1e13772caec9f075b8261a6be4b12ee035ca77ae13b2946bf1bb','2026-07-15 06:47:43','email_password','Windows Desktop','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36','2026-07-14 18:47:43'),(7,2,'Uttam Thakur','uttamthakur11411@gmail.com','9795700178','scrypt:32768:8:1$QYCD4O4BDrZlrqsB$287a3cbdb77bfdafd85d20105cc39bd392cb422911dfb09747a27f98f5ecda61fec28f0796ad1e13772caec9f075b8261a6be4b12ee035ca77ae13b2946bf1bb','2026-07-15 07:28:59','email_password','Windows Desktop','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36','2026-07-14 19:28:59'),(8,2,'Uttam Thakur','uttamthakur11411@gmail.com','9795700178','scrypt:32768:8:1$QYCD4O4BDrZlrqsB$287a3cbdb77bfdafd85d20105cc39bd392cb422911dfb09747a27f98f5ecda61fec28f0796ad1e13772caec9f075b8261a6be4b12ee035ca77ae13b2946bf1bb','2026-07-15 08:08:26','email_password','Windows Desktop','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36','2026-07-14 20:08:26'),(9,2,'Uttam Thakur','uttamthakur11411@gmail.com','9795700178','scrypt:32768:8:1$QYCD4O4BDrZlrqsB$287a3cbdb77bfdafd85d20105cc39bd392cb422911dfb09747a27f98f5ecda61fec28f0796ad1e13772caec9f075b8261a6be4b12ee035ca77ae13b2946bf1bb','2026-07-15 08:08:26','email_password','Windows Desktop','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36','2026-07-14 20:08:26'),(10,2,'Uttam Thakur','uttamthakur11411@gmail.com','9795700178','scrypt:32768:8:1$QYCD4O4BDrZlrqsB$287a3cbdb77bfdafd85d20105cc39bd392cb422911dfb09747a27f98f5ecda61fec28f0796ad1e13772caec9f075b8261a6be4b12ee035ca77ae13b2946bf1bb','2026-07-15 11:52:23','email_password','Windows Desktop','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36','2026-07-14 23:52:23');
/*!40000 ALTER TABLE `user_login_activity` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `full_name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `mobile` varchar(15) NOT NULL,
  `password` varchar(255) NOT NULL,
  `gender` enum('Male','Female','Other') DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `profile_photo` varchar(255) DEFAULT NULL,
  `address` text,
  `otp_code` varchar(10) DEFAULT NULL,
  `otp_expires_at` datetime DEFAULT NULL,
  `reset_code` varchar(10) DEFAULT NULL,
  `reset_expires_at` datetime DEFAULT NULL,
  `email_verified` tinyint(1) DEFAULT '0',
  `verification_token` varchar(255) DEFAULT NULL,
  `is_admin` tinyint(1) DEFAULT '0',
  `last_seen` datetime DEFAULT NULL,
  `auth_provider` varchar(20) DEFAULT NULL,
  `last_login_at` datetime DEFAULT NULL,
  `login_count` int DEFAULT '0',
  `last_login_ip` varchar(50) DEFAULT NULL,
  `last_login_method` varchar(20) DEFAULT NULL,
  `last_login_device` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'Uttam Thakur','uttamthakur1141@gmail.com','9795700178','scrypt:32768:8:1$clo6WLYVDhob7fao$4d8cccea38c1573e98056337574f2144dc7dd0102fb9c95ce50b004df340a5eb27573326f1d2f05fbe118cd03e5ba16446899688a892ea95aa4b2f44cc532de6','Male','2026-07-06 10:09:16',NULL,NULL,'391710','2026-07-10 21:20:40',NULL,NULL,0,NULL,0,NULL,NULL,NULL,0,NULL,NULL,NULL),(2,'Uttam Thakur','uttamthakur11411@gmail.com','9795700178','scrypt:32768:8:1$QYCD4O4BDrZlrqsB$287a3cbdb77bfdafd85d20105cc39bd392cb422911dfb09747a27f98f5ecda61fec28f0796ad1e13772caec9f075b8261a6be4b12ee035ca77ae13b2946bf1bb','Male','2026-07-06 10:39:00','uploads/profile_2_1000095636.jpg','dfhrtgjhrtf',NULL,NULL,'879824','2026-07-09 08:46:47',0,NULL,0,'2026-07-15 11:52:23',NULL,'2026-07-15 11:52:23',10,'127.0.0.1',NULL,'Windows Desktop'),(3,'Uttam Thakur','uttamthakur11@gmail.com','9795700178','scrypt:32768:8:1$TZbFYGRwVItGnhUf$36cc9fe72fdbfd352f0b9aa7413f7f6d484b43b85870dccd2b22ad30d11ef82a06cfddc696445e41c2cd42eb540c04c94c29edc86dc3a39d639f70aee628ce34','Male','2026-07-06 11:20:24',NULL,NULL,NULL,NULL,NULL,NULL,0,NULL,0,NULL,NULL,NULL,0,NULL,NULL,NULL),(4,'uipih','uttamthakur111@gmail.com','9795700178','scrypt:32768:8:1$tn4UHDvNNQ8LkDLW$5455f0db03353deac8b2b2ae0118294328eedfe7c2b2041cf19e26e2993b17419424d3262ce757dc6346284a982ce8c26d24e7459038122656f548709e0b4bf0','Male','2026-07-07 10:41:59',NULL,NULL,NULL,NULL,NULL,NULL,0,NULL,0,NULL,NULL,NULL,0,NULL,NULL,NULL),(5,'hrfhdfhdhh','uttamthakur1@gmail.com','9795700178','scrypt:32768:8:1$9SHAXoEXgBxNp9dK$cb8b33e549a6111179ef1f2de3806a8066edcd6a7b280261953825a4316ca5591067a5fd654247d0dae672cbded3ac9e125b08b890b65430418be66d7574ea64','Female','2026-07-07 11:07:44',NULL,NULL,NULL,NULL,NULL,NULL,0,NULL,0,NULL,NULL,NULL,0,NULL,NULL,NULL),(6,'Uttam Thakur','uttamthakur0@gmail.com','9795700178','scrypt:32768:8:1$QQXYJ5IMp7nPjYeF$2af075af2d16e9a2bb12815b36307a3699810eeec8ed4ebff4681078b28e6f6fda30e149f3850ff83907f065854d0f0b5d14380fb572e338bec004bb60aa5a52','Female','2026-07-07 11:08:21',NULL,NULL,NULL,NULL,NULL,NULL,0,NULL,0,NULL,NULL,NULL,0,NULL,NULL,NULL),(7,'Uttam Thakur','uttamthakur00@gmail.com','9795700178','scrypt:32768:8:1$piqVovZKpDrFAp5W$dcc223cf3c8a631351e36415da89411276953426c3a56927c5cc55f9ed797a256eff4ad518f92a7115bd6f9ec9ce34a429091b463ddd24c0370bb7a65d76784c','Male','2026-07-07 11:09:05',NULL,NULL,NULL,NULL,NULL,NULL,0,NULL,0,NULL,NULL,NULL,0,NULL,NULL,NULL),(8,'Singh','uu@gmail.com','9795700185','scrypt:32768:8:1$WJoHItMnT0oP5tTm$35209f9b2156fb10c7dfcee51b578366aafcb02a848cca13e1a04e716d1c3c43b63df7c0ad26162617abff423c7bb94cba6dbad31b588dad0a43b605408ecf19','Male','2026-07-07 11:11:43',NULL,NULL,NULL,NULL,NULL,NULL,0,NULL,0,NULL,NULL,NULL,0,NULL,NULL,NULL),(9,'fdhbdbnfdbdfbdfbdf','uttamthaku1@gmail.com','9795700178','scrypt:32768:8:1$sTJdWaPiGQwHcAHm$9eeeeded13f6e3df5346a35f12c7d5467a90facb3b4d9af0a24b149af49af997aefc4cb88750acfdc637c382d2edfde1c72279b0db549baedb02a544f561bc5b','Female','2026-07-07 19:57:26',NULL,NULL,NULL,NULL,'490446','2026-07-08 08:09:40',0,'3a8f3a8f61ea429e94bad24272b33c14',0,NULL,NULL,NULL,0,NULL,NULL,NULL),(10,'Customer','','','scrypt:32768:8:1$ZjmJynAhvSyviPve$0cfaa060eb6d6de75b13513955067fd58e00a7d43408c16b9214b32260bed0f4ebf0773fbfb3b8d3668d61d0ec90ac678d7a71c526fbbf83210a81938a0aadd9','Other','2026-07-08 20:56:55',NULL,NULL,NULL,NULL,NULL,NULL,1,'07aafbc479dc4cb4929c5eaa052451a0',0,NULL,'github',NULL,0,NULL,NULL,NULL),(11,'c c c  ','utta@gmail.com','9795700178','scrypt:32768:8:1$bq47sGMfdyMSJi2I$666dc01ea3e5a37f54acf1141ac114c86354e70b827fefd672a38b2d955d30e9d143d0941eb86647897bab8be7d0709e7a2f5a70437477e311ee1c4988464790','Female','2026-07-08 21:11:16',NULL,NULL,NULL,NULL,NULL,NULL,0,'c08a322ee4bb40c28d426f3ad39b3adb',0,NULL,NULL,NULL,0,NULL,NULL,NULL),(12,'Google User','google-f858d0d6@social.local','','scrypt:32768:8:1$NARmy3jM0ErZvHle$3c02ebe61ceb6c68245dbcbccf5dfb56febb9a42e077399271d05e4125018b5c7f3abc0cc06abcddec03aa5390f38c6804922042b3bd84bd30b776dd2ceef470','Other','2026-07-08 21:12:07',NULL,NULL,NULL,NULL,NULL,NULL,1,'c091ef2cc58d4e8bbc3e90026687906b',0,NULL,'google',NULL,0,NULL,NULL,NULL),(13,'GitHub User','github-5810114b@social.local','','scrypt:32768:8:1$AS4sJckUPAUB7QFD$a84b2b46328cdd040a685d45e1b23612ed0b71a09d6b8efde0220f027e8d3aadcb8cae5e964662cff213c1aa125a9fa7de5e1b53bee529780abc83b6f5936549','Other','2026-07-08 21:12:12',NULL,NULL,NULL,NULL,NULL,NULL,1,'45a5af5bc3ec4ec8a05c3b73f2b27ed7',0,NULL,'github',NULL,0,NULL,NULL,NULL),(14,'Google User','google-72065ae9@social.local','','scrypt:32768:8:1$4bcJu2TAcNgRIi3e$8ed4ffdb1923629712469979f8b77f5571c02e9c798a699fd3488b8460c5f7509eb3c976c9a14e16da46bb265e73c461c5f2418e833ce4a851a06590378f662b','Other','2026-07-08 21:15:16',NULL,NULL,NULL,NULL,NULL,NULL,1,'d01691b95e064c5f9608e18b41482a1f',0,NULL,'google',NULL,0,NULL,NULL,NULL),(15,'Google User','google-e7cb6261@social.local','','scrypt:32768:8:1$OwTFBiL2RBetQ5Nw$13fef402ed26c3ebb3adcb801ba2b5595ba5e04509fc1ad990922ae7b97857be1f84942b07029a18664e2a7e895425c070ec42ff970ad14ece35dcea18e4b505','Other','2026-07-08 21:15:32',NULL,NULL,NULL,NULL,NULL,NULL,1,'b977e7f21761450b8526b6f328fcebc7',0,NULL,'google',NULL,0,NULL,NULL,NULL),(16,'GitHub User','github-69e07435@social.local','','scrypt:32768:8:1$xtG3rej5jlGKRxaD$11455f5e03621b1673a3b151c5f6d7e29df54995b84d988df7e14ec610c8034e46c111668427b5d32523c6cc8091110d317e39d3e559970d2c2de7861f077470','Other','2026-07-08 21:15:41',NULL,NULL,NULL,NULL,NULL,NULL,1,'cba0af5e4e05422b9d69be1eee426a1c',0,NULL,'github',NULL,0,NULL,NULL,NULL),(17,'Google User','google-ba9d620b@social.local','','scrypt:32768:8:1$plCz4l0RSNCP74vL$a95c6c404ddc4bfc76e858bc7eb400cb664a5b73f1910296c2201ee6fbf0b87230433583241614020084b1d8827bc58a30c64bbdc578506fc74dc08860dc8bc5','Other','2026-07-08 21:15:49',NULL,NULL,NULL,NULL,NULL,NULL,1,'5d160ca27c2c4c3a893e511a90e4cf6c',0,NULL,'google',NULL,0,NULL,NULL,NULL),(18,'Google User','google-da7f01ba@social.local','','scrypt:32768:8:1$pR7jzO18ZfLYP43B$cd4aeb08d80115bdd60f30eace9ecc4ddd7e385bcd4bc06b26ca75fd0ee418ea01681ecd36b6645caf3c469d1f51a973bbf9db612e576f481d3d3b057d8629f3','Other','2026-07-08 21:18:35',NULL,NULL,NULL,NULL,NULL,NULL,1,'0a974994e272458087fb13defdd930fc',0,NULL,'google',NULL,0,NULL,NULL,NULL),(19,'Google User','google-a972758b@social.local','','scrypt:32768:8:1$0qWkpwHCNTLivis9$51885c91336ed12751d4f40b9790512de98fd996ae1fa9b32100033b54d96ea5b5ea4b67e304901d0ccbecf7b8b8af41239b6948e15c462e844a9711f1569aef','Other','2026-07-08 21:29:11',NULL,NULL,NULL,NULL,NULL,NULL,1,'1fac880c6e594c8a8edd81a32bb17516',0,NULL,'google',NULL,0,NULL,NULL,NULL),(20,'Google User','google-098e9e14@social.local','','scrypt:32768:8:1$F42SUlC7P6v0A6My$97802e8d246ca5389b7c1fb2a6baa9159b941dedc1f49409a8add565a8772848700194ab52b8c9b49f3aa9e8522eec4eb0523b7d0432772bdde12eb0060c019e','Other','2026-07-08 21:29:11',NULL,NULL,NULL,NULL,NULL,NULL,1,'2494d79f451c4135bb36c49599d7ab9c',0,NULL,'google',NULL,0,NULL,NULL,NULL);
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `wishlist`
--

DROP TABLE IF EXISTS `wishlist`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `wishlist` (
  `wishlist_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `product_id` int DEFAULT NULL,
  PRIMARY KEY (`wishlist_id`),
  KEY `user_id` (`user_id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `wishlist_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `wishlist_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `wishlist`
--

LOCK TABLES `wishlist` WRITE;
/*!40000 ALTER TABLE `wishlist` DISABLE KEYS */;
INSERT INTO `wishlist` VALUES (1,2,1),(3,2,4),(4,2,5),(5,2,7),(6,2,6),(7,2,9);
/*!40000 ALTER TABLE `wishlist` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-07-16  1:37:58
