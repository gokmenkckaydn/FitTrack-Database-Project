-- MySQL dump 10.13  Distrib 8.0.45, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: fittrackdb
-- ------------------------------------------------------
-- Server version	8.0.45

DROP DATABASE IF EXISTS fitTrackDB;

CREATE DATABASE fitTrackDB
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE fitTrackDB;

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `bodystats`
--

DROP TABLE IF EXISTS `bodystats`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `bodystats` (
  `statId` int NOT NULL AUTO_INCREMENT,
  `userId` int NOT NULL,
  `weight` float NOT NULL,
  `height` float NOT NULL,
  `neck` float DEFAULT NULL,
  `waist` float DEFAULT NULL,
  `hip` float DEFAULT NULL,
  `bodyFat` float DEFAULT NULL,
  `tdee` float DEFAULT NULL,
  `recordedAt` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`statId`),
  KEY `userId` (`userId`),
  CONSTRAINT `bodystats_ibfk_1` FOREIGN KEY (`userId`) REFERENCES `users` (`userId`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `bodystats`
--

LOCK TABLES `bodystats` WRITE;
/*!40000 ALTER TABLE `bodystats` DISABLE KEYS */;
INSERT INTO `bodystats` VALUES (1,1,75.5,180,38.5,83,0,17.8,2550,'2026-05-10 21:23:59'),(2,1,74.8,180,38,81.5,0,16.9,2520,'2026-05-17 21:23:59'),(3,1,74,180,37.8,80,0,16.2,2500,'2026-05-24 21:23:59'),(4,2,84,176,40,92,0,23.5,2700,'2026-05-10 21:23:59'),(5,2,83,176,39.5,90.5,0,22.8,2670,'2026-05-17 21:23:59'),(6,2,82,176,39,89,0,22,2650,'2026-05-24 21:23:59'),(7,3,61.5,165,32,72,94,25.5,2100,'2026-05-10 21:23:59'),(8,3,60.8,165,31.8,71,93.5,24.7,2070,'2026-05-17 21:23:59'),(9,3,60,165,31.5,70,93,24,2050,'2026-05-24 21:23:59');
/*!40000 ALTER TABLE `bodystats` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dailylogs`
--

DROP TABLE IF EXISTS `dailylogs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dailylogs` (
  `logId` int NOT NULL AUTO_INCREMENT,
  `userId` int NOT NULL,
  `foodId` int NOT NULL,
  `amount` float NOT NULL,
  `mealType` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `loggedAt` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`logId`),
  KEY `userId` (`userId`),
  KEY `foodId` (`foodId`),
  CONSTRAINT `dailylogs_ibfk_1` FOREIGN KEY (`userId`) REFERENCES `users` (`userId`) ON DELETE CASCADE,
  CONSTRAINT `dailylogs_ibfk_2` FOREIGN KEY (`foodId`) REFERENCES `foods` (`foodId`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dailylogs`
--

LOCK TABLES `dailylogs` WRITE;
/*!40000 ALTER TABLE `dailylogs` DISABLE KEYS */;
INSERT INTO `dailylogs` VALUES (1,1,1,0.8,'Kahvaltı','2026-05-24 08:30:00'),(2,1,10,1,'Kahvaltı','2026-05-24 08:35:00'),(3,1,11,2,'Kahvaltı','2026-05-24 08:40:00'),(4,1,6,1.5,'Öğle Yemeği','2026-05-24 13:00:00'),(5,1,2,2,'Öğle Yemeği','2026-05-24 13:05:00'),(6,1,21,1.5,'Öğle Yemeği','2026-05-24 13:10:00'),(7,1,8,1.2,'Akşam Yemeği','2026-05-24 19:30:00'),(8,1,3,2,'Akşam Yemeği','2026-05-24 19:35:00'),(9,1,22,2,'Akşam Yemeği','2026-05-24 19:40:00'),(10,1,19,1.2,'Atıştırmalık','2026-05-24 16:00:00'),(11,1,18,0.3,'Atıştırmalık','2026-05-24 16:10:00'),(12,1,1,0.7,'Kahvaltı','2026-05-23 08:30:00'),(13,1,6,1.6,'Öğle Yemeği','2026-05-23 13:00:00'),(14,1,2,2,'Öğle Yemeği','2026-05-23 13:05:00'),(15,1,9,1.5,'Akşam Yemeği','2026-05-23 19:30:00'),(16,1,10,1,'Kahvaltı','2026-05-22 08:30:00'),(17,1,5,1,'Kahvaltı','2026-05-22 08:35:00'),(18,1,7,1.5,'Öğle Yemeği','2026-05-22 13:00:00'),(19,1,4,2,'Akşam Yemeği','2026-05-22 19:30:00'),(20,2,1,1,'Kahvaltı','2026-05-24 08:20:00'),(21,2,7,1.5,'Öğle Yemeği','2026-05-24 13:10:00'),(22,2,2,2.5,'Öğle Yemeği','2026-05-24 13:15:00'),(23,2,10,1,'Atıştırmalık','2026-05-24 16:30:00'),(24,3,1,0.5,'Kahvaltı','2026-05-24 09:00:00'),(25,3,12,1.5,'Kahvaltı','2026-05-24 09:05:00'),(26,3,6,1,'Öğle Yemeği','2026-05-24 13:00:00'),(27,3,21,2,'Akşam Yemeği','2026-05-24 19:00:00');
/*!40000 ALTER TABLE `dailylogs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `foods`
--

DROP TABLE IF EXISTS `foods`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `foods` (
  `foodId` int NOT NULL AUTO_INCREMENT,
  `foodName` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `brand` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT 'GENEL',
  `carb` float NOT NULL,
  `protein` float NOT NULL,
  `kcal` float NOT NULL,
  `fat` float NOT NULL,
  `unit` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`foodId`)
) ENGINE=InnoDB AUTO_INCREMENT=24 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `foods`
--

LOCK TABLES `foods` WRITE;
/*!40000 ALTER TABLE `foods` DISABLE KEYS */;
INSERT INTO `foods` VALUES (1,'Yulaf Ezmesi','GENEL',66.3,16.9,389,6.9,'g'),(2,'Beyaz Pirinc Pismis','GENEL',28.2,2.7,130,0.3,'g'),(3,'Bulgur Pismis','GENEL',18.6,3.1,83,0.2,'g'),(4,'Makarna Pismis','GENEL',25,5,131,1.1,'g'),(5,'Tam Bugday Ekmegi','GENEL',43.1,12.4,247,4.2,'g'),(6,'Tavuk Gogsu Pismis','GENEL',0,31,165,3.6,'g'),(7,'Dana Kiyma Pismis','GENEL',0,26,217,11.8,'g'),(8,'Ton Baligi Suda','GENEL',0,24,116,1,'g'),(9,'Somon Pismis','GENEL',0,22.1,206,12.4,'g'),(10,'Yumurta Haslanmis','GENEL',1.1,12.6,155,10.6,'g'),(11,'Sut Tam Yagli','GENEL',4.8,3.2,61,3.3,'ml'),(12,'Yogurt Tam Yagli','GENEL',4.7,3.5,61,3.3,'g'),(13,'Beyaz Peynir','GENEL',3.5,14.2,264,21,'g'),(14,'Lor Peyniri','GENEL',3.4,11,98,4.3,'g'),(15,'Nohut Haslanmis','GENEL',27.4,8.9,164,2.6,'g'),(16,'Yesil Mercimek Haslanmis','GENEL',20.1,9,116,0.4,'g'),(17,'Zeytinyagi','GENEL',0,0,884,100,'g'),(18,'Badem','GENEL',21.6,21.2,579,49.9,'g'),(19,'Muz','GENEL',22.8,1.1,89,0.3,'g'),(20,'Elma','GENEL',13.8,0.3,52,0.2,'g'),(21,'Brokoli','GENEL',6.6,2.8,34,0.4,'g'),(22,'Domates','GENEL',3.9,0.9,18,0.2,'g'),(23,'Salatalik','GENEL',3.6,0.7,15,0.1,'g');
/*!40000 ALTER TABLE `foods` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `goals`
--

DROP TABLE IF EXISTS `goals`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `goals` (
  `goalId` int NOT NULL AUTO_INCREMENT,
  `userId` int NOT NULL,
  `targetWeight` float DEFAULT NULL,
  `targetFat` float DEFAULT NULL,
  `dailyDeficit` float DEFAULT NULL,
  `deadline` date DEFAULT NULL,
  PRIMARY KEY (`goalId`),
  UNIQUE KEY `userId` (`userId`),
  CONSTRAINT `goals_ibfk_1` FOREIGN KEY (`userId`) REFERENCES `users` (`userId`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `goals`
--

LOCK TABLES `goals` WRITE;
/*!40000 ALTER TABLE `goals` DISABLE KEYS */;
INSERT INTO `goals` VALUES (1,1,70,13,500,'2026-08-22'),(2,2,78,18,500,'2026-09-01'),(3,3,58,21,300,'2026-08-07');
/*!40000 ALTER TABLE `goals` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `userId` int NOT NULL AUTO_INCREMENT,
  `firstName` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `lastName` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `gender` enum('Male','Female','Other') COLLATE utf8mb4_unicode_ci NOT NULL,
  `age` int NOT NULL,
  `height` float NOT NULL,
  `weight` float NOT NULL,
  PRIMARY KEY (`userId`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

-- No seed users: sign up your own account from the app's register screen.
LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-05-24 21:27:25
